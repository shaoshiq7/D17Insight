"""Optional: export a standalone model after training; not needed by predict.py."""
import argparse
from pathlib import Path


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="models/qwen15b")
    p.add_argument("--adapter", default="runs/lora/adapter")
    p.add_argument("--out", default="runs/merged")
    a = p.parse_args()
    import torch
    from transformers import AutoTokenizer, AutoModelForCausalLM
    from peft import PeftModel
    if Path(a.out).exists() and any(Path(a.out).iterdir()):
        raise ValueError('Choose an empty output directory')
    base = AutoModelForCausalLM.from_pretrained(a.model, local_files_only=True,
                                               torch_dtype=torch.float32)
    model = PeftModel.from_pretrained(base, a.adapter, local_files_only=True)
    model = model.merge_and_unload()
    model.save_pretrained(a.out, safe_serialization=True)
    AutoTokenizer.from_pretrained(a.model, local_files_only=True).save_pretrained(a.out)
    print(Path(a.out).resolve())


if __name__ == '__main__':
    main()
