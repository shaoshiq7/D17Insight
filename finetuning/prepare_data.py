#!/usr/bin/env python3
"""Prepare official Spider 1.0 for a small, database-disjoint SFT experiment.

Only train_spider.json is used for training. The official dev split stays intact.
Dependencies: Python standard library only.
"""

import argparse
import hashlib
import json
import random
from pathlib import Path


SQL_TYPES = {
    "number": "REAL", "text": "TEXT", "time": "TEXT",
    "boolean": "INTEGER", "others": "TEXT",
}


def read_json(path):
    with path.open(encoding="utf-8-sig") as handle:
        value = json.load(handle)
    if not isinstance(value, list):
        raise ValueError(f"Expected a JSON list: {path}")
    return value


def quote(name):
    return '"' + str(name).replace('"', '""') + '"'


def schema_text(table, style):
    """Serialize schema using original SQLite identifiers, including PK/FK."""
    names = table["table_names_original"]
    columns = table["column_names_original"]
    types = table["column_types"]
    primary = set(table.get("primary_keys", []))
    foreign = table.get("foreign_keys", [])
    if len(columns) != len(types):
        raise ValueError(f"Column/type count mismatch: {table['db_id']}")

    def column_ref(index):
        table_id, name = columns[index]
        if not 0 <= table_id < len(names):
            raise ValueError(f"Invalid key column in {table['db_id']}: {index}")
        return table_id, name

    for index in primary:
        column_ref(index)
    for source, target in foreign:
        column_ref(source)
        column_ref(target)

    chunks = []
    for table_id, table_name in enumerate(names):
        own = [(i, name) for i, (tid, name) in enumerate(columns) if tid == table_id]
        if not own:
            raise ValueError(f"Table has no columns: {table['db_id']}.{table_name}")
        definitions = [
            f"{quote(name)} {SQL_TYPES.get(types[index], 'TEXT')}"
            for index, name in own
        ]
        keys = [quote(name) for index, name in own if index in primary]
        if keys:
            definitions.append("PRIMARY KEY (" + ", ".join(keys) + ")")
        for source, target in foreign:
            source_table, source_name = column_ref(source)
            target_table, target_name = column_ref(target)
            if source_table == table_id:
                definitions.append(
                    f"FOREIGN KEY ({quote(source_name)}) REFERENCES "
                    f"{quote(names[target_table])} ({quote(target_name)})"
                )
        if style == "ddl":
            chunks.append(
                f"CREATE TABLE {quote(table_name)} (\n  "
                + ",\n  ".join(definitions) + "\n);"
            )
        else:
            chunks.append(quote(table_name) + " (" + "; ".join(definitions) + ")")
    return "\n\n".join(chunks)


def one_line_sql(query):
    """Remove layout newlines/tabs without changing quoted values/identifiers.

    A newline inside a quoted value cannot be written losslessly to Spider's
    line-oriented gold format, so fail instead of silently changing that value.
    """
    result, i, closing = [], 0, None
    while i < len(query):
        char = query[i]
        if closing is not None:
            if char in "\r\n\t":
                raise ValueError("SQL has a newline/tab in a quoted token; cannot write dev.gold losslessly")
            result.append(char)
            if char == closing:
                if closing != "]" and i + 1 < len(query) and query[i + 1] == closing:
                    result.append(query[i + 1])
                    i += 1
                else:
                    closing = None
        else:
            if char in "'\"`[":
                closing = "]" if char == "[" else char
                result.append(char)
            elif query[i:i + 2] == "--":
                raise ValueError("SQL line comments are unsupported in line-oriented dev.gold")
            else:
                result.append(" " if char in "\r\n\t" else char)
        i += 1
    if closing is not None:
        raise ValueError("Unterminated quoted token in SQL")
    return "".join(result).strip()


def make_row(raw, index, schemas, split):
    db_id = raw["db_id"]
    question, query = raw["question"], raw["query"]
    if not isinstance(question, str) or not isinstance(query, str) or not query.strip():
        raise ValueError(f"Invalid question/query in {split} row {index}")
    content = (
        "You are an SQLite expert. Given the database schema and question, "
        "generate one correct SQLite query. Return only SQL, without explanations "
        "or Markdown fences.\n\n"
        f"Database: {db_id}\n\nSchema:\n{schemas[db_id]}\n\n"
        f"Question: {question}\n\nSQL:"
    )
    return {
        "id": f"{split}_{index}",
        "db_id": db_id,
        "question": question,
        "query": query,
        "conversations": [
            {"role": "user", "content": content},
            {"role": "assistant", "content": query},
        ],
        "sql_type": "sqlite",
    }


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def prepare(spider, out, style="ddl", holdout_ratio=0.1, seed=42):
    spider, out = Path(spider).resolve(), Path(out).resolve()
    if not 0 <= holdout_ratio < 1:
        raise ValueError("--holdout-ratio must be in [0, 1)")
    sources = {name: spider / name for name in ("train_spider.json", "dev.json", "tables.json")}
    for path in sources.values():
        if not path.is_file():
            raise FileNotFoundError(f"Missing {path}; --spider must point to the directory containing tables.json")
    train_raw = read_json(sources["train_spider.json"])
    dev_raw = read_json(sources["dev.json"])
    tables = read_json(sources["tables.json"])
    if not train_raw or not dev_raw:
        raise ValueError("train_spider.json and dev.json must both be nonempty")
    by_id = {}
    for table in tables:
        db_id = table["db_id"]
        if db_id in by_id:
            raise ValueError(f"Duplicate tables.json database: {db_id}")
        by_id[db_id] = table
    train_dbs = sorted({row["db_id"] for row in train_raw})
    dev_dbs = sorted({row["db_id"] for row in dev_raw})
    if set(train_dbs) & set(dev_dbs):
        raise ValueError(f"Training/dev database overlap: {sorted(set(train_dbs) & set(dev_dbs))}")
    used_dbs = sorted(set(train_dbs) | set(dev_dbs))
    for db_id in used_dbs:
        if not isinstance(db_id, str) or Path(db_id).name != db_id or any(c in db_id for c in "\r\n\t\\/"):
            raise ValueError(f"Invalid database id: {db_id!r}")
        if db_id not in by_id:
            raise ValueError(f"Missing schema in tables.json: {db_id}")
        db_path = spider / "database" / db_id / f"{db_id}.sqlite"
        if not db_path.is_file():
            raise FileNotFoundError(f"Missing SQLite database: {db_path}; download the complete Spider archive")
        with db_path.open("rb") as handle:
            if handle.read(16) != b"SQLite format 3\x00":
                raise ValueError(f"Invalid SQLite file/header: {db_path}")
    if holdout_ratio > 0 and len(train_dbs) < 2:
        raise ValueError("Need at least two training databases to make a database-disjoint holdout")
    shuffled = train_dbs.copy()
    random.Random(seed).shuffle(shuffled)
    valid_count = min(len(shuffled) - 1, max(1, round(len(shuffled) * holdout_ratio))) if holdout_ratio else 0
    valid_dbs = set(shuffled[:valid_count])
    schemas = {db_id: schema_text(by_id[db_id], style) for db_id in used_dbs}
    train_rows, valid_rows = [], []
    for index, raw in enumerate(train_raw):
        row = make_row(raw, index, schemas, "train_spider")
        (valid_rows if raw["db_id"] in valid_dbs else train_rows).append(row)
    dev_rows = [make_row(raw, index, schemas, "dev") for index, raw in enumerate(dev_raw)]
    # Validate gold SQL before writing any output files.
    gold = [one_line_sql(row["query"]) + "\t" + row["db_id"] for row in dev_rows]
    train_final_dbs = sorted(set(train_dbs) - valid_dbs)
    metadata = {
        "source": "Official Spider 1.0; train_spider.json only (train_others.json excluded)",
        "spider_dir": str(spider),
        "schema": style,
        "seed": seed,
        "holdout_ratio_by_database": holdout_ratio,
        "counts": {"train": len(train_rows), "valid": len(valid_rows), "dev": len(dev_rows)},
        "database_counts": {"train": len(train_final_dbs), "valid": len(valid_dbs), "dev": len(dev_dbs)},
        "database_ids": {"train": train_final_dbs, "valid": sorted(valid_dbs), "dev": dev_dbs},
        "database_disjoint": True,
        "sqlite_files_checked": len(used_dbs),
        "source_sha256": {name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in sources.items()},
        "notes": [
            "Validation databases are selected only from train_spider.json.",
            "Official dev examples and their order are preserved; never used for training.",
            "Schema uses original identifiers, columns, primary keys and foreign keys; no database cell values.",
            "DDL column types are coarse Spider annotations, not introspected SQLite storage types.",
        ],
    }
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in (("train", train_rows), ("valid", valid_rows), ("dev", dev_rows)):
        write_json(out / f"{name}.json", rows)
    (out / "dev.gold").write_text("\n".join(gold) + "\n", encoding="utf-8")
    write_json(out / "metadata.json", metadata)
    print(json.dumps({"output": str(out), **metadata}, ensure_ascii=False, indent=2))
    return metadata


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spider", required=True, type=Path, help="Directory containing train_spider.json, dev.json, tables.json, database/")
    parser.add_argument("--out", default=Path("data"), type=Path)
    parser.add_argument("--schema", choices=("ddl", "compact"), default="ddl")
    parser.add_argument("--holdout-ratio", type=float, default=0.1)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    try:
        prepare(args.spider, args.out, args.schema, args.holdout_ratio, args.seed)
    except (KeyError, TypeError, ValueError, FileNotFoundError, OSError) as exc:
        parser.exit(1, f"Data preparation failed: {exc}\n")


if __name__ == "__main__":
    main()
