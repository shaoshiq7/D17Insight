"""Independently audit the generated dataset; never report empty-schema checks as EX.

Usage: python validate_dataset.py --dataset PATH --raw SPIDER_SOURCE_DIRECTORY
The decoder is loaded from the sibling build_dataset.py, or dataset/scripts.
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import sqlite3
import sys
import time

import sqlglot


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def normalized(query):
    trees = sqlglot.parse(query, read="sqlite")
    if len(trees) != 1 or trees[0] is None:
        raise ValueError("Expected one SQL statement")
    return trees[0].sql(dialect="sqlite", normalize=True, pretty=False)


def load_codec(dataset):
    candidates = [Path(__file__).with_name("build_dataset.py"), dataset / "scripts/build_dataset.py"]
    path = next((path for path in candidates if path.is_file()), None)
    if path is None:
        raise FileNotFoundError("Cannot locate sibling or dataset/scripts/build_dataset.py")
    spec = importlib.util.spec_from_file_location("spider_dataset_codec_for_validation", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def validate(dataset, raw):
    started = time.monotonic()
    errors = []
    checked_rows = 0
    decoded_rows = 0
    prompt_rows = 0
    compilation_rows = 0
    input_target_leaks = 0
    databases = {}
    compiled = set()
    checks = {}

    def check(condition, message, details=None):
        if not condition:
            errors.append({"check": message, "details": details})
        return bool(condition)

    report = {
        "passed": False,
        "validation_scope": "Source identity, count and split integrity, prompt consistency, codec round-trip, and EXPLAIN QUERY PLAN against empty SQLite schemas. No real Spider row execution, model inference, or EX accuracy measurement.",
        "sqlglot_version": sqlglot.__version__,
        "sqlite_version": sqlite3.sqlite_version,
    }
    try:
        originals = read_json(raw / "train_spider.json")
        dev = read_json(raw / "dev.json")
        original_schemas = {row["db_id"]: row for row in read_json(raw / "tables.json")}
        rows = read_jsonl(dataset / "samples.jsonl")
        selection = read_json(dataset / "selection.json")
        domain_mapping = read_json(dataset / "domain_mapping.json")
        contract = read_json(dataset / "queryspec_contract.json")
        split_ids = read_json(dataset / "split_ids.json")
        codec = load_codec(dataset)
        by_id = {row["id"]: row for row in rows}
        source_indices = [row["provenance"]["source_index"] for row in rows]
        database_ids = {row["db_id"] for row in rows}
        domain_ids = {row["domain_id"] for row in rows}
        sql_norms = {row["id"]: normalized(row["target_sql"]) for row in rows}
        actual_counts = {
            "samples": len(rows),
            "unique_sample_ids": len(by_id),
            "unique_source_indices": len(set(source_indices)),
            "unique_db_question": len({(row["db_id"], row["original_question"]) for row in rows}),
            "unique_raw_sql": len({row["target_sql"] for row in rows}),
            "unique_normalized_sql": len(set(sql_norms.values())),
            "unique_db_raw_sql": len({(row["db_id"], row["target_sql"]) for row in rows}),
            "unique_db_normalized_sql": len({(row["db_id"], sql_norms[row["id"]]) for row in rows}),
            "databases": len(database_ids),
            "custom_topics": len(domain_ids),
            "official_dev_database_overlap": len(database_ids & {row["db_id"] for row in dev}),
        }
        report["counts"] = actual_counts
        for key, expected in {
            "samples": 5015, "unique_sample_ids": 5015, "unique_source_indices": 5015,
            "unique_db_question": 5015, "unique_raw_sql": 2831, "unique_normalized_sql": 2831,
            "unique_db_raw_sql": 2831, "unique_db_normalized_sql": 2831,
            "databases": 112, "official_dev_database_overlap": 0,
        }.items():
            check(actual_counts[key] == expected, "count:" + key, {"expected": expected, "actual": actual_counts[key]})
        check(set(source_indices) == set(selection["source_indices"]), "selection source indices equal samples")
        check(len(selection["source_indices"]) == 5015, "selection index count")
        check(set(selection["db_ids"]) == database_ids, "selection database IDs equal samples")
        check(selection["source_sha256"] == hashlib.sha256((raw / "train_spider.json").read_bytes()).hexdigest(), "selected source SHA256")

        mapping_pairs = []
        check(0 < len(domain_mapping) < 112, "business domain count is positive and below database count")
        check(len({item['domain_id'] for item in domain_mapping}) == len(domain_mapping), "unique business domain IDs")
        taxonomy = read_json(dataset / "domain_taxonomy.json")
        check(taxonomy['domains'] == domain_mapping, "taxonomy domains equal mapping")
        for item in domain_mapping:
            check(bool(item["db_ids"]), "each business domain has databases", item)
            mapping_pairs.extend((db, item["domain_id"]) for db in item["db_ids"])
        mapping = dict(mapping_pairs)
        check(len(mapping_pairs) == len(mapping) == 112, "112 databases each assigned to exactly one business domain")
        check(len(set(mapping.values())) == len(domain_mapping), "all business domains used")
        check(set(mapping) == database_ids and set(mapping.values()) == domain_ids, "domain mapping covers samples")
        configs, ddls = {}, {}
        for db in sorted(database_ids):
            configs[db] = read_json(dataset / "semantic_configs" / f"{db}.json")
            schema = read_json(dataset / "schemas" / f"{db}.json")
            ddls[db] = (dataset / "schemas" / f"{db}.sql").read_text(encoding="utf-8").strip()
            check(schema["original_spider_schema"] == original_schemas[db], "original schema unchanged", db)
            check(configs[db]["dataset_id"] == db and configs[db]["domain_id"] == mapping[db], "config dataset/topic mapping", db)
            conn = sqlite3.connect(":memory:")
            conn.executescript(ddls[db])
            databases[db] = conn
        checks["ddl_schemas_created"] = len(databases)

        for row in rows:
            sid = row["id"]
            db = row["db_id"]
            try:
                original = originals[row["provenance"]["source_index"]]
                check(row["original_question"] == original["question"], "original question unchanged", sid)
                check(row["target_sql"] == original["query"], "original SQL unchanged", sid)
                check(db == original["db_id"], "original database unchanged", sid)
                check(row["provenance"]["split"] == "train_spider", "source split is train_spider", sid)
                check(row["domain_id"] == mapping[db], "sample topic mapping", sid)
                check(row["query_spec"]["dataset_id"] == db, "QuerySpec dataset matches sample", sid)
                expected_sql_id = hashlib.sha256(sql_norms[sid].encode()).hexdigest()[:20]
                check(row["sql_id"] == expected_sql_id, "SQL ID matches canonical SQL", sid)
                decoded = codec.decode(row["query_spec"]["request"], contract["operators"], configs[db]["metrics"])
                decoded_sql = decoded.sql(dialect="sqlite", normalize=True)
                if check(normalized(decoded_sql) == sql_norms[sid], "codec round-trip matches target SQL", sid):
                    decoded_rows += 1
                compile_key = (db, row["target_sql"])
                if compile_key not in compiled:
                    databases[db].execute("EXPLAIN QUERY PLAN " + row["target_sql"]).fetchall()
                    databases[db].execute("EXPLAIN QUERY PLAN " + decoded_sql).fetchall()
                    compiled.add(compile_key)
                compilation_rows += 1
                checked_rows += 1
            except Exception as exc:
                errors.append({"check": "sample validation exception", "sample_id": sid, "error": str(exc)})

        splits, split_db_sets, split_sql_sets, split_raw_sets = {}, {}, {}, {}
        for name in ("train", "valid"):
            conversations = read_json(dataset / f"{name}.json")
            ids = [item["id"] for item in conversations]
            splits[name] = ids
            check(ids == split_ids[name], "split IDs equal conversation IDs", name)
            check(len(ids) == len(set(ids)), "no duplicate IDs inside split", name)
            split_db_sets[name] = {item["db_id"] for item in conversations}
            split_sql_sets[name] = {sql_norms[sid] for sid in ids}
            split_raw_sets[name] = {by_id[sid]["target_sql"] for sid in ids}
            for item in conversations:
                sid = item["id"]
                try:
                    row = by_id[sid]
                    check(item["db_id"] == row["db_id"], "conversation database matches sample", sid)
                    turns = item["conversations"]
                    check([turn["role"] for turn in turns] == ["user", "assistant"], "conversation role order", sid)
                    user = turns[0]["content"]
                    check(turns[1]["content"] == row["target_sql"], "assistant target SQL unchanged", sid)
                    _, query_part = user.split("\n\nQuerySpec:\n", 1)
                    query_text, rest = query_part.split("\n\nSemanticConfig:\n", 1)
                    config_text, ddl = rest.split("\n\nSchema:\n", 1)
                    check(json.loads(query_text) == row["query_spec"], "prompt QuerySpec matches sample", sid)
                    context = json.loads(config_text)
                    full_config = configs[row["db_id"]]
                    if context == full_config:
                        check(ddl.strip() == ddls[row["db_id"]], "prompt full Schema matches DDL file", sid)
                    else:
                        check(context['dataset_id'] == row['db_id'] and context['version'] == full_config['version'] and context['dialect'] == 'sqlite', 'projected prompt config identity', sid)
                        referenced = {t.name.lower() for t in sqlglot.parse_one(row['target_sql'], read='sqlite').find_all(sqlglot.exp.Table)}
                        selected_entities = [e for e in full_config['entities'] if e['id'].lower() in referenced]
                        names = {e['id'] for e in selected_entities}
                        fields = [f for f in full_config['fields'] if f['table'] in names]
                        expected_entities = {
                            entity['id']: {
                                'label': entity['label'],
                                'fields': {field['column']: field['type'] for field in fields if field['table'] == entity['id']},
                                'primary_keys': [field['column'] for field in fields if field['table'] == entity['id'] and field['is_primary_key']],
                            } for entity in selected_entities
                        }
                        check(context['entities'] == expected_entities, 'projected prompt entities and fields match config', sid)
                        check(context['relationships'] == [rel for rel in full_config['relationships'] if rel['from'].rsplit('.', 1)[0] in names and rel['to'].rsplit('.', 1)[0] in names], 'projected relationships match config', sid)
                        used_metrics = set()
                        def walk(value):
                            if isinstance(value, dict):
                                if 'metric' in value:
                                    used_metrics.add(value['metric'])
                                for child in value.values():
                                    walk(child)
                            elif isinstance(value, list):
                                for child in value:
                                    walk(child)
                        walk(row['query_spec'])
                        expected_metrics = {key: {'operator': full_config['metrics'][key]['operator'], 'kind': 'parameterized_aggregate'} for key in used_metrics}
                        check(context['metrics'] == expected_metrics, 'projected metrics match config', sid)
                        check(context['policy'] == {'read_only': True, 'implicit_filters': [], 'default_aggregation': None}, 'projected prompt policy', sid)
                        prompt_ddl_statements = {tree.sql(dialect='sqlite', normalize=True) for tree in sqlglot.parse(ddl, read='sqlite')}
                        full_ddl_statements = {tree.sql(dialect='sqlite', normalize=True) for tree in sqlglot.parse(ddls[row['db_id']], read='sqlite') if tree.this.this.name in names}
                        check(prompt_ddl_statements == full_ddl_statements, 'projected prompt DDL matches full schema', sid)
                    raw_leak = row["target_sql"] in user
                    canonical_leak = sql_norms[sid] in user
                    if raw_leak or canonical_leak:
                        input_target_leaks += 1
                    check(not raw_leak and not canonical_leak, "no complete target SQL string in user input", sid)
                    prompt_rows += 1
                except Exception as exc:
                    errors.append({"check": "prompt validation exception", "sample_id": sid, "error": str(exc)})
        combined_ids = splits["train"] + splits["valid"]
        check(len(combined_ids) == 5015 and set(combined_ids) == set(by_id), "train+valid cover all 5015 samples exactly")
        check(not set(splits["train"]) & set(splits["valid"]), "train/valid sample ID isolation")
        check(not split_db_sets["train"] & split_db_sets["valid"], "train/valid database isolation")
        check(not split_sql_sets["train"] & split_sql_sets["valid"], "train/valid canonical SQL isolation")
        check(not split_raw_sets["train"] & split_raw_sets["valid"], "train/valid raw SQL isolation")
        report["split_counts"] = {
            "train": len(splits["train"]), "valid": len(splits["valid"]),
            "train_databases": len(split_db_sets["train"]), "valid_databases": len(split_db_sets["valid"]),
            "database_overlap": len(split_db_sets["train"] & split_db_sets["valid"]),
            "normalized_sql_overlap": len(split_sql_sets["train"] & split_sql_sets["valid"]),
            "raw_sql_overlap": len(split_raw_sets["train"] & split_raw_sets["valid"]),
        }
        catalog = read_jsonl(dataset / "unique_sql.jsonl")
        check(len(catalog) == 2831, "unique SQL catalog count")
        check({item["sql_id"] for item in catalog} == {row["sql_id"] for row in rows}, "catalog SQL IDs match samples")
        catalog_members = []
        for item in catalog:
            check(normalized(item["sql"]) == item["normalized_sql"], "catalog normalized SQL valid", item["sql_id"])
            for sid in item["sample_ids"]:
                row = by_id[sid]
                check(row["target_sql"] == item["sql"] and row["db_id"] == item["db_id"] and row["sql_id"] == item["sql_id"], "catalog group matches sample", sid)
                catalog_members.append(sid)
        check(Counter(catalog_members) == Counter(by_id.keys()), "catalog membership covers each sample once")
        checks.update({
            "source_rows_checked": checked_rows,
            "codec_roundtrip_samples": decoded_rows,
            "empty_sqlite_compilation_samples": compilation_rows,
            "empty_sqlite_compilation_unique_db_sql": len(compiled),
            "prompt_conversations_checked": prompt_rows,
            "complete_target_sql_strings_found_in_inputs": input_target_leaks,
        })
        for key in ("source_rows_checked", "codec_roundtrip_samples", "empty_sqlite_compilation_samples", "prompt_conversations_checked"):
            check(checks[key] == 5015, "all samples checked:" + key, checks[key])
    except Exception as exc:
        errors.append({"check": "validation setup or fatal exception", "error": type(exc).__name__ + ": " + str(exc)})
    finally:
        for conn in databases.values():
            conn.close()
    report.update({"passed": not errors, "checks": checks, "error_count": len(errors), "errors": errors[:100], "elapsed_seconds": round(time.monotonic() - started, 3)})
    destination = dataset / "validation_report.json"
    destination.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return not errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", required=True, type=Path)
    parser.add_argument("--raw", required=True, type=Path)
    args = parser.parse_args()
    sys.exit(0 if validate(args.dataset.resolve(), args.raw.resolve()) else 1)
