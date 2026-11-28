import argparse
from pathlib import Path
from common import sha256, write_json


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--repo", default="Qwen/Qwen2.5-1.5B-Instruct")
    p.add_argument("--out", default="models/qwen15b")
    p.add_argument("--source", choices=["modelscope", "hf"], default="modelscope")
    p.add_argument("--revision", default=None)
    a = p.parse_args()
    if a.source == "modelscope":
        from modelscope.hub.snapshot_download import snapshot_download
        snapshot_download(a.repo, local_dir=a.out, revision=a.revision,
                          ignore_patterns=["*.bin", "*.pt", "*.gguf"])
    else:
        from huggingface_hub import snapshot_download
        snapshot_download(a.repo, local_dir=a.out, revision=a.revision,
                          ignore_patterns=["*.bin", "*.pt", "*.gguf"])
    files = sorted(Path(a.out).glob("*.safetensors"))
    if not files or not (Path(a.out) / "config.json").exists():
        raise RuntimeError("Missing model weights/config after download")
    tracked = files + [Path(a.out) / "config.json", Path(a.out) / "tokenizer_config.json"]
    write_json(Path(a.out) / "download_manifest.json", {
        "repo": a.repo, "source": a.source, "requested_revision": a.revision,
        "sha256": {x.name: sha256(x) for x in tracked}})
    print("Downloaded and hashed:", Path(a.out).resolve())


if __name__ == "__main__":
    main()
