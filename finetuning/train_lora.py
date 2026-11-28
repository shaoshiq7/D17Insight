"""Single-GPU assistant-only SFT baseline, using XiYan-compatible JSON data."""
import argparse
import json
from pathlib import Path
from common import read_rows, training_example, sha256, write_json


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="models/qwen15b")
    p.add_argument("--train", default="data/train.json")
    p.add_argument("--valid", default="data/valid.json")
    p.add_argument("--out", default="runs/lora")
    p.add_argument("--max-length", type=int, default=4096)
    p.add_argument("--batch-size", type=int, default=1)
    p.add_argument("--grad-accum", type=int, default=16)
    p.add_argument("--epochs", type=float, default=3)
    p.add_argument("--lr", type=float, default=2e-4)
    p.add_argument("--rank", type=int, default=16)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--max-steps", type=int, default=-1)
    p.add_argument("--limit", type=int, default=0)
    p.add_argument("--resume", default=None)
    a = p.parse_args()
    import torch
    import transformers
    import peft
    import accelerate
    from transformers import AutoTokenizer, AutoModelForCausalLM, Trainer, TrainingArguments, set_seed
    from peft import LoraConfig, get_peft_model
    from packaging.version import Version
    if Version(transformers.__version__) < Version("4.37.0"):
        raise RuntimeError("transformers must be >=4.37.0")
    if not torch.cuda.is_available():
        raise RuntimeError("GPU unavailable: start AutoDL in GPU mode and run nvidia-smi")
    if Path(a.out).exists() and any(Path(a.out).iterdir()) and not a.resume:
        raise ValueError("Output directory is not empty; choose a fresh --out or use --resume")
    set_seed(a.seed)
    tokenizer = AutoTokenizer.from_pretrained(a.model, local_files_only=True)
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"
    token_stats = {}

    def encode(path, name):
        rows = read_rows(path)
        if a.limit:
            rows = rows[:a.limit]
        encoded = [training_example(tokenizer, row, a.max_length) for row in rows]
        kept = [row for row in encoded if row is not None]
        token_stats[name] = {"input_count": len(rows), "kept": len(kept),
                             "skipped_too_long": len(rows) - len(kept)}
        print(name, token_stats[name], flush=True)
        if not kept:
            raise ValueError(f"No complete examples fit max-length: {name}")
        return kept

    train = encode(a.train, "train")
    valid = encode(a.valid, "valid")
    bf16 = torch.cuda.is_bf16_supported()
    model = AutoModelForCausalLM.from_pretrained(
        a.model, local_files_only=True, torch_dtype=torch.bfloat16 if bf16 else torch.float16,
        attn_implementation="sdpa")
    model.config.use_cache = False
    model = get_peft_model(model, LoraConfig(
        task_type="CAUSAL_LM", r=a.rank, lora_alpha=2 * a.rank, lora_dropout=0.05,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        bias="none"))
    model.enable_input_require_grads()
    model.print_trainable_parameters()

    def collate(features):
        width = ((max(len(f["input_ids"]) for f in features) + 7) // 8) * 8
        batch = {k: [] for k in ["input_ids", "attention_mask", "labels"]}
        for f in features:
            pad = width - len(f["input_ids"])
            batch["input_ids"].append(f["input_ids"] + [tokenizer.pad_token_id] * pad)
            batch["attention_mask"].append(f["attention_mask"] + [0] * pad)
            batch["labels"].append(f["labels"] + [-100] * pad)
        return {k: torch.tensor(v, dtype=torch.long) for k, v in batch.items()}

    smoke = a.max_steps > 0
    args = TrainingArguments(
        output_dir=a.out, num_train_epochs=a.epochs, max_steps=a.max_steps,
        per_device_train_batch_size=a.batch_size, per_device_eval_batch_size=1,
        gradient_accumulation_steps=a.grad_accum, learning_rate=a.lr,
        lr_scheduler_type="cosine", warmup_ratio=0.05, weight_decay=0.01,
        bf16=bf16, fp16=not bf16, gradient_checkpointing=True,
        gradient_checkpointing_kwargs={"use_reentrant": False},
        eval_strategy="no" if smoke else "epoch",
        save_strategy="steps" if smoke else "epoch", save_steps=50,
        save_total_limit=2, load_best_model_at_end=not smoke,
        metric_for_best_model="eval_loss", greater_is_better=False,
        prediction_loss_only=True, logging_steps=1 if smoke else 10,
        report_to="none", seed=a.seed, data_seed=a.seed, optim="adamw_torch",
        dataloader_num_workers=0, label_names=["labels"])
    trainer = Trainer(model=model, args=args, train_dataset=train,
                      eval_dataset=valid, data_collator=collate)
    write_json(Path(a.out) / "run_config.json", {
        "cli": vars(a), "token_stats": token_stats,
        "versions": {"torch": torch.__version__, "transformers": transformers.__version__,
                     "peft": peft.__version__, "accelerate": accelerate.__version__},
        "gpu": torch.cuda.get_device_name(0),
        "train_sha256": sha256(a.train), "valid_sha256": sha256(a.valid),
        "model_config_sha256": sha256(Path(a.model) / "config.json"),
        "precision": "bf16" if bf16 else "fp16"})
    result = trainer.train(resume_from_checkpoint=a.resume)
    trainer.save_model(str(Path(a.out) / "adapter"))
    tokenizer.save_pretrained(str(Path(a.out) / "adapter"))
    trainer.save_state()
    trainer.save_metrics("train", result.metrics)
    print("Adapter saved:", Path(a.out) / "adapter", flush=True)


if __name__ == "__main__":
    main()
