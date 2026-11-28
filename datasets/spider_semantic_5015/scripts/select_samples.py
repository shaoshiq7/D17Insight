"""Select a quota-defined Spider training subset without fabricating examples.

Run with the evaluation venv (requires sqlglot). All selected indices point to
untouched question/query entries in the source train_spider.json. SQLite checks
use empty schema stubs, NOT the real Spider database contents.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import random
import sqlite3

import sqlglot


def quoted(identifier):
    return '"' + identifier.replace('"', '""') + '"'


def normalize_sql(query):
    statements = sqlglot.parse(query, read="sqlite")
    if len(statements) != 1 or statements[0] is None:
        raise ValueError("Expected exactly one SQL statement")
    return statements[0].sql(dialect="sqlite", normalize=True, pretty=False)


def empty_database(schema):
    db = sqlite3.connect(":memory:")
    for table_index, table in enumerate(schema["table_names_original"]):
        columns = []
        for column_index, (owner_index, name) in enumerate(schema["column_names_original"]):
            if owner_index == table_index:
                coarse_type = schema["column_types"][column_index]
                sql_type = {"number": "REAL", "boolean": "INTEGER"}.get(coarse_type, "TEXT")
                columns.append(f"{quoted(name)} {sql_type}")
        db.execute(f"CREATE TABLE {quoted(table)} ({', '.join(columns)})")
    return db


def select(raw_directory, output, seed=42, sample_count=5015, sql_count=2831, database_count=112):
    train = json.loads((raw_directory / "train_spider.json").read_text(encoding="utf-8"))
    dev = json.loads((raw_directory / "dev.json").read_text(encoding="utf-8"))
    schemas = {
        row["db_id"]: row
        for row in json.loads((raw_directory / "tables.json").read_text(encoding="utf-8"))
    }
    dev_ids = {row["db_id"] for row in dev}
    train_ids = {row["db_id"] for row in train}
    assert not train_ids & dev_ids, "Source train/dev database overlap"
    databases = {}
    parse_cache, compile_cache = {}, {}
    exclusions = Counter()
    excluded_examples = []
    seen = set()
    seen_questions = set()
    accepted = []
    norm_by_index = {}
    for index, row in enumerate(train):
        key = (row["db_id"], row["question"], row["query"])
        if key in seen:
            exclusions["duplicate_db_question_query"] += 1
            continue
        seen.add(key)
        question_key = (row["db_id"], row["question"])
        if question_key in seen_questions:
            exclusions["duplicate_db_question_different_sql"] += 1
            continue
        try:
            if row["query"] not in parse_cache:
                parse_cache[row["query"]] = normalize_sql(row["query"])
            normalized = parse_cache[row["query"]]
        except Exception as exc:
            exclusions["sqlglot_parse_failed"] += 1
            excluded_examples.append({"source_index": index, "db_id": row["db_id"], "stage": "parse", "error": str(exc)})
            continue
        compile_key = (row["db_id"], row["query"])
        if compile_key not in compile_cache:
            try:
                if row["db_id"] not in databases:
                    databases[row["db_id"]] = empty_database(schemas[row["db_id"]])
                db = databases[row["db_id"]]
                db.execute("EXPLAIN QUERY PLAN " + row["query"]).fetchall()
                db.execute("EXPLAIN QUERY PLAN " + normalized).fetchall()
                compile_cache[compile_key] = None
            except Exception as exc:
                compile_cache[compile_key] = str(exc)
        if compile_cache[compile_key] is not None:
            exclusions["empty_sqlite_compile_failed"] += 1
            excluded_examples.append({"source_index": index, "db_id": row["db_id"], "stage": "empty_sqlite_compile", "error": compile_cache[compile_key]})
            continue
        accepted.append(index)
        norm_by_index[index] = normalized
        seen_questions.add(question_key)

    rng = random.Random(seed)
    available_per_db = Counter(train[index]["db_id"] for index in accepted)
    chosen_databases = sorted(available_per_db, key=lambda db: (-available_per_db[db], db))[:database_count]
    assert len(chosen_databases) == database_count
    chosen_set = set(chosen_databases)

    # Each canonical SQL belongs to one database and one original SQL spelling.
    # This makes both global raw-SQL and global normalized-SQL counts exact.
    global_groups = defaultdict(lambda: defaultdict(list))
    for index in accepted:
        row = train[index]
        if row["db_id"] in chosen_set:
            global_groups[norm_by_index[index]][(row["db_id"], row["query"])].append(index)
    groups = []
    for normalized, variants in sorted(global_groups.items()):
        winner, indices = min(
            variants.items(),
            key=lambda item: (-len(item[1]), -available_per_db[item[0][0]], item[0]),
        )
        shuffled = list(indices)
        rng.shuffle(shuffled)
        groups.append({"db_id": winner[0], "query": winner[1], "normalized": normalized, "indices": shuffled, "tie": rng.random()})
    groups.sort(key=lambda group: (-len(group["indices"]), group["tie"], group["normalized"]))
    by_db = defaultdict(list)
    for group in groups:
        by_db[group["db_id"]].append(group)
    assert set(by_db) == chosen_set, "A database lost all groups to cross-database deduplication"
    # Reserve one group per chosen database before filling the remaining quota.
    picked = [by_db[db][0] for db in chosen_databases]
    picked_norms = {group["normalized"] for group in picked}
    for group in groups:
        if len(picked) == sql_count:
            break
        if group["normalized"] not in picked_norms:
            picked.append(group)
            picked_norms.add(group["normalized"])
    assert len(picked) == sql_count, (len(picked), sql_count)
    capacity = sum(len(group["indices"]) for group in picked)
    assert capacity >= sample_count, {"capacity": capacity, "required": sample_count}
    selected = [group["indices"][0] for group in picked]
    extras = [index for group in picked for index in group["indices"][1:]]
    rng.shuffle(extras)
    selected.extend(extras[:sample_count - len(selected)])
    selected.sort()
    rows = [train[index] for index in selected]
    stats = {
        "samples": len(rows),
        "unique_source_indices": len(set(selected)),
        "unique_db_question_query": len({(row["db_id"], row["question"], row["query"]) for row in rows}),
        "unique_db_question": len({(row["db_id"], row["question"]) for row in rows}),
        "unique_raw_sql": len({row["query"] for row in rows}),
        "unique_normalized_sql": len({norm_by_index[index] for index in selected}),
        "unique_db_raw_sql": len({(row["db_id"], row["query"]) for row in rows}),
        "unique_db_normalized_sql": len({(train[index]["db_id"], norm_by_index[index]) for index in selected}),
        "databases": len({row["db_id"] for row in rows}),
        "official_dev_database_overlap": len({row["db_id"] for row in rows} & dev_ids),
        "selected_group_total_sample_capacity": capacity,
    }
    assert stats["samples"] == sample_count
    assert stats["unique_db_question_query"] == sample_count
    assert stats["unique_db_question"] == sample_count
    assert stats["unique_raw_sql"] == stats["unique_normalized_sql"] == sql_count
    assert stats["databases"] == database_count
    payload = {
        "seed": seed,
        "source_split": "train_spider.json",
        "source_sha256": hashlib.sha256((raw_directory / "train_spider.json").read_bytes()).hexdigest(),
        "normalization": "sqlglot.parse(query, read='sqlite')[0].sql(dialect='sqlite', normalize=True, pretty=False); preserve literal values",
        "sqlglot_version": sqlglot.__version__,
        "sqlite_version": sqlite3.sqlite_version,
        "selection_method": "Quota-defined subset; top 112 databases by accepted source sample count; favor SQL groups with more distinct source questions; seed 42 breaks group ties and samples paraphrases. One original SQL spelling and one database per globally normalized SQL group. Reserve at least one group per database.",
        "domain_note": "112 counts distinct db_id / database business topics; no official Spider domain taxonomy was provided in the source schemas.",
        "source_stats": {
            "train_rows": len(train), "train_databases": len(train_ids), "dev_rows": len(dev), "dev_databases": len(dev_ids),
            "schema_records": len(schemas), "train_unique_raw_sql": len({row['query'] for row in train}),
            "accepted_rows_after_checks": len(accepted),
        },
        "exclusions": dict(exclusions),
        "excluded_examples": excluded_examples,
        "validation_scope": "SQLGlot parsing and original+normalized SQL EXPLAIN QUERY PLAN against empty SQLite schemas reconstructed from tables.json; not execution equivalence against the real Spider SQLite contents.",
        "stats": stats,
        "db_ids": sorted(chosen_databases),
        "source_indices": selected,
        "per_database": [
            {"db_id": db, "samples": sum(row["db_id"] == db for row in rows), "unique_sql": len({row["query"] for row in rows if row["db_id"] == db})}
            for db in sorted(chosen_databases)
        ],
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"output": str(output), "stats": stats, "exclusions": dict(exclusions)}, ensure_ascii=False, indent=2))
    for db in databases.values():
        db.close()
    return payload


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw", type=Path, default=Path(__file__).resolve().parent / "raw")
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent / "selection.json")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    select(args.raw, args.output, args.seed)
