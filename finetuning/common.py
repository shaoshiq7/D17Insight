"""Shared formatting; requires only the standard library at import time."""
import hashlib
import json
from pathlib import Path


def read_rows(path):
    rows = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(rows, list) or not rows:
        raise ValueError(f"Expected a nonempty JSON list: {path}")
    return rows


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def prompt_ids(tokenizer, row):
    messages = row["conversations"]
    if len(messages) != 2 or messages[0]["role"] != "user" or messages[1]["role"] != "assistant":
        raise ValueError("Expected exactly one user turn and one assistant SQL turn")
    return tokenizer.apply_chat_template(messages[:1], tokenize=True, add_generation_prompt=True)


def training_example(tokenizer, row, max_length):
    prefix = prompt_ids(tokenizer, row)
    full = tokenizer.apply_chat_template(row["conversations"], tokenize=True, add_generation_prompt=False)
    if full[:len(prefix)] != prefix or len(full) <= len(prefix):
        raise ValueError("Chat template prefix mismatch, or no assistant target")
    # Do not truncate off the SQL or silently train on a partial schema.
    if len(full) > max_length:
        return None
    return {"input_ids": full, "attention_mask": [1] * len(full),
            "labels": [-100] * len(prefix) + full[len(prefix):]}


def sql_line(text):
    """Strip an optional code fence; preserve spaces in literals and identifiers."""
    text = text.strip()
    if text.startswith("```"):
        parts = text.split("\n", 1)
        if len(parts) == 2:
            text = parts[1].rsplit("```", 1)[0].strip()
    # Do not search for SELECT inside prose: that would hide generation failures.
    # Multiline SQL with -- comments must keep its line boundaries. sqlparse can
    # remove comments while preserving literals before the line is flattened.
    if "\n" in text or "\r" in text or "\t" in text:
        import sqlparse
        text = sqlparse.format(text, strip_comments=True)
    # Newlines within literals cannot be represented faithfully in line-based
    # evaluator input. Reject those instead of changing the literal value.
    quote = None
    output = []
    for char in text:
        if quote:
            if char in "\n\r\t":
                raise ValueError("A literal/identifier contains a line delimiter")
            if char == quote:
                quote = None
            output.append(char)
        else:
            if char in "'\"`":
                quote = char
            output.append(" " if char in "\n\r\t" else char)
    return "".join(output).strip() or "SELECT FROM"
