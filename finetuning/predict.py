import argparse
import json
from pathlib import Path
from common import prompt_ids, read_rows, sql_line, sha256, write_json


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="models/qwen15b")
    p.add_argument("--adapter", default=None)
    p.add_argument("--data", default="data/dev.json")
    p.add_argument("--out", required=True)
    p.add_argument("--limit", type=int, default=0)
    p.add_argument("--max-input-tokens", type=int, default=16384)
    p.add_argument("--max-new-tokens", type=int, default=512)
    a = p.parse_args()
    import torch
    from transformers import AutoTokenizer, AutoModelForCausalLM, set_seed
    from tqdm import tqdm
    if not torch.cuda.is_available():
        raise RuntimeError("GPU unavailable")
    set_seed(42)
    tok = AutoTokenizer.from_pretrained(a.model, local_files_only=True)
    if tok.pad_token_id is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(
        a.model, local_files_only=True,
        torch_dtype=torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16,
        attn_implementation="sdpa").to("cuda")
    if a.adapter:
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, a.adapter, local_files_only=True)
    model.eval()
    model.config.use_cache = True
    rows = read_rows(a.data)
    if a.limit:
        rows = rows[:a.limit]
    encoded = [prompt_ids(tok, row) for row in rows]
    longest = max(map(len, encoded))
    if longest > a.max_input_tokens or longest + a.max_new_tokens > model.config.max_position_embeddings:
        raise ValueError(f"Longest prompt has {longest} tokens; increase --max-input-tokens within model context. No dev rows were dropped.")
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    raw_path = Path(str(out) + ".jsonl")
    gold_path = Path(str(out) + ".gold")
    with out.open("w", encoding="utf-8", newline="\n") as f, raw_path.open("w", encoding="utf-8") as raw, gold_path.open("w", encoding="utf-8", newline="\n") as gold:
        for row, ids in tqdm(list(zip(rows, encoded))):
            inputs = torch.tensor([ids], dtype=torch.long, device="cuda")
            with torch.inference_mode():
                generated = model.generate(
                    input_ids=inputs, attention_mask=torch.ones_like(inputs),
                    max_new_tokens=a.max_new_tokens, do_sample=False, num_beams=1,
                    temperature=None, top_p=None, top_k=None,
                    pad_token_id=tok.pad_token_id, eos_token_id=tok.eos_token_id)
            response = tok.decode(generated[0, len(ids):], skip_special_tokens=True)
            formatting_error = None
            try:
                sql = sql_line(response)
            except ValueError as e:
                sql, formatting_error = "SELECT FROM", str(e)
            target = row["conversations"][1]["content"]
            f.write(sql + "\n")
            gold.write(sql_line(target) + "\t" + row["db_id"] + "\n")
            raw.write(json.dumps({"id": row["id"], "db_id": row["db_id"], "raw": response,
                                  "pred": sql, "gold": target, "formatting_error": formatting_error,
                                  "input_tokens": len(ids),
                                  "hit_generation_limit": generated.shape[1] - len(ids) >= a.max_new_tokens}, ensure_ascii=False) + "\n")
            f.flush()
            gold.flush()
            raw.flush()
    write_json(str(out) + ".meta.json", {"cli": vars(a), "rows": len(rows),
        "data_sha256": sha256(a.data), "longest_prompt": longest,
        "pred_sha256": sha256(out), "gold_sha256": sha256(gold_path)})
    print("Prediction:", out, "Gold:", gold_path)


if __name__ == "__main__":
    main()
