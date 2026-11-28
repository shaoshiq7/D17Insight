"""Publish PostgreSQL business snapshots, authoritative semantics and RAG documents."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import uuid
from datetime import date
from pathlib import Path

import yaml
from psycopg import sql
from psycopg.types.json import Jsonb

from .database import DatabaseSettings, initialize_metadata
from .retrieval import (
    EmbeddingClient,
    HybridRetriever,
    RetrievalSettings,
    vector_literal,
)


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-z][a-z0-9_]{0,62}", value):
        raise ValueError(
            "Names must be lowercase PostgreSQL identifiers, at most 63 characters"
        )
    return value


def csv_table(path, content=None):
    """Trusted CSV importer; business rows are never sent to embedding/rerank APIs."""
    frozen = path.read_bytes() if content is None else content
    with io.StringIO(frozen.decode("utf-8-sig"), newline="") as stream:
        reader = csv.reader(stream)
        columns = next(reader)
        if not columns or len(set(columns)) != len(columns):
            raise ValueError("CSV headers must be unique")
        for column in columns:
            identifier(column)
        rows = [[v if v != "" else None for v in row] for row in reader]
    if any(len(row) != len(columns) for row in rows):
        raise ValueError("CSV row width does not match headers")
    types = []
    for index in range(len(columns)):
        values = [row[index] for row in rows if row[index] is not None]
        dtype = "TEXT"
        if values and all(re.fullmatch(r"-?\d+", v) for v in values):
            dtype = "NUMERIC(38,0)"
        elif values and all(re.fullmatch(r"-?\d+(?:\.\d+)?", v) for v in values):
            dtype = "NUMERIC(38,10)"
        elif values and all(re.fullmatch(r"\d{4}-\d{2}-\d{2}", v) for v in values):
            for value in values:
                date.fromisoformat(value)
            dtype = "DATE"
        types.append(dtype)
    return columns, types, rows


def build_documents(config, base):
    """Search text locates datasets and supplies knowledge, never semantic authority."""
    output = []

    def add(dataset_id, kind, key, text, metadata=None):
        if not text.strip():
            raise ValueError("Retrieval documents must have nonempty text")
        for start in range(0, len(text), 3500):
            output.append(
                {
                    "document_id": f"{dataset_id}:{kind}:{key}:{start // 3500}",
                    "dataset_id": dataset_id,
                    "kind": kind,
                    "text": text[start : start + 3500],
                    "metadata": metadata or {},
                }
            )

    datasets = {d["id"]: d for d in config["datasets"]}
    if len(datasets) != len(config["datasets"]):
        raise ValueError("Duplicate dataset IDs")
    for ds in datasets.values():
        ds_id = ds["id"]
        add(
            ds_id,
            "dataset",
            ds_id,
            f"Dataset 数据集 {ds_id}: {ds['description']}\n"
            f"Aliases 别名: {', '.join(ds.get('aliases', []))}\n"
            f"Source tables 数据表: {', '.join(ds.get('source_tables', config['tables']))}\n"
            f"Dimensions 可用维度: {', '.join(ds['dimensions'])}\n"
            f"Metrics 指标: {', '.join(ds['metrics'])}",
        )
        for field in ds["fields"]:
            name = field["name"]
            meaning = ds.get("field_descriptions", {}).get(name, name)
            add(
                ds_id,
                "field",
                name,
                f"{ds_id} 字段 {name}: {meaning}; 类型 {field['type']}",
            )
        for name in ds["dimensions"]:
            add(
                ds_id,
                "dimension",
                name,
                f"{ds_id} 可用分析维度 {name}: {ds.get('field_descriptions', {}).get(name, name)}",
            )
        for name, metric in ds["metrics"].items():
            add(
                ds_id,
                "metric",
                name,
                f"{ds_id} 业务指标 {name}: {metric['description']}",
            )
    for item in config.get("business_documents", []):
        text = item.get("text", "")
        if item.get("path"):
            text = (base / item["path"]).resolve().read_text(encoding="utf-8")
        for ds_id in item["dataset_ids"]:
            if ds_id not in datasets:
                raise ValueError("Business document references an unknown dataset")
            add(
                ds_id,
                "business_document",
                item["id"],
                f"{item['title']}\n{text}",
                {"title": item["title"]},
            )
    from .query import validate_spec_definition, validate_sql_tree

    for item in config.get("verified_queries", []):
        if not item.get("reviewed_by"):
            raise ValueError("Verified query requires reviewed_by provenance")
        ds = datasets[item["spec"]["dataset_id"]]
        spec = validate_spec_definition(item["spec"], ds)
        tree = validate_sql_tree(spec, ds, item["sql"])
        add(
            ds["id"],
            "verified_query",
            item["id"],
            f"已审核查询示例: {item['question']}\n{tree.sql(dialect='postgres')}",
            {
                "reviewed_by": item["reviewed_by"],
                "semantic_version": str(ds["version"]),
                "authority": "example_only; validate each new QuerySpec and SQL",
            },
        )
    ids = [d["document_id"] for d in output]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate retrieval document IDs")
    return output


def prepare(config_path: str | Path, root: str | Path, *, catalog_id=None) -> dict:
    """Publish data, semantics, RAG text and vectors in one PostgreSQL transaction."""
    config_path, root = Path(config_path).resolve(), Path(root).resolve()
    root.mkdir(parents=True, exist_ok=True)
    settings, retrieval = DatabaseSettings.from_env(), RetrievalSettings.from_env()
    config_bytes = config_path.read_bytes()
    config = yaml.safe_load(config_bytes.decode("utf-8"))
    catalog_id = identifier(catalog_id or config.get("catalog_id", "sales"))
    digest = hashlib.sha256(config_bytes)
    digest.update(retrieval.embedding_space.encode())
    digest.update(settings.metadata_schema.encode())
    tables = {}
    for name, relative in config["tables"].items():
        identifier(name)
        source = (config_path.parent / relative).resolve()
        digest.update(name.encode())
        source_bytes = source.read_bytes()
        digest.update(source_bytes)
        tables[name] = csv_table(source, source_bytes)
    for item in config.get("business_documents", []):
        if item.get("path"):
            body = (config_path.parent / item["path"]).resolve().read_bytes()
            digest.update(body)
            item["text"] = body.decode("utf-8")
            # Keep the exact hashed bytes; never reread a changing source at indexing.
            item.pop("path")
    digest.update(b"postgres-semantic-rag-v1")
    snapshot_id = digest.hexdigest()
    schema, profiles = "business_" + snapshot_id[:32], {}
    with settings.connect(readonly=False) as db:
        db.execute(
            "SELECT pg_advisory_xact_lock(hashtext('datagen:metadata-initialize'))"
        )
        initialize_metadata(db, settings, retrieval.dimensions)
        db.execute(
            "SELECT pg_advisory_xact_lock(hashtext(%s))", (settings.metadata_schema,)
        )
        exists = db.execute(
            sql.SQL("SELECT snapshot_id FROM {} WHERE snapshot_id=%s").format(
                settings.table("catalog_snapshots")
            ),
            (snapshot_id,),
        ).fetchone()
        if not exists:
            db.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
            db.execute(
                sql.SQL("SET LOCAL search_path TO {}, pg_catalog").format(
                    sql.Identifier(schema)
                )
            )
            for name, (columns, types, rows) in tables.items():
                declarations = sql.SQL(", ").join(
                    sql.SQL("{} {}").format(sql.Identifier(col), sql.SQL(dtype))
                    for col, dtype in zip(columns, types)
                )
                db.execute(
                    sql.SQL("CREATE TABLE {} ({})").format(
                        sql.Identifier(name), declarations
                    )
                )
                with db.cursor().copy(
                    sql.SQL("COPY {} FROM STDIN").format(sql.Identifier(name))
                ) as copy:
                    for row in rows:
                        copy.write_row(row)
                profile = {"rows": len(rows), "columns": []}
                for column, dtype in zip(columns, types):
                    nulls, distinct = db.execute(
                        sql.SQL(
                            "SELECT COUNT(*)-COUNT({0}),COUNT(DISTINCT {0}) FROM {1}"
                        ).format(sql.Identifier(column), sql.Identifier(name))
                    ).fetchone()
                    profile["columns"].append(
                        {
                            "name": column,
                            "type": dtype,
                            "nulls": nulls,
                            "distinct": distinct,
                        }
                    )
                profiles[name] = profile
            for rel in config.get("relationships", []):
                target, key = rel["target_table"], identifier(rel["target_key"])
                source, source_key = rel["source_table"], identifier(rel["source_key"])
                if target not in tables or source not in tables:
                    raise ValueError(
                        "Relationship references an unknown physical table"
                    )
                if db.execute(
                    sql.SQL("SELECT COUNT(*) != COUNT(DISTINCT {}) FROM {}").format(
                        sql.Identifier(key), sql.Identifier(target)
                    )
                ).fetchone()[0]:
                    raise ValueError("Relationship target must be non-null and unique")
                missing = db.execute(
                    sql.SQL(
                        "SELECT COUNT(*) FROM {} s LEFT JOIN {} t ON s.{}=t.{} WHERE t.{} IS NULL"
                    ).format(
                        sql.Identifier(source),
                        sql.Identifier(target),
                        sql.Identifier(source_key),
                        sql.Identifier(key),
                        sql.Identifier(key),
                    )
                ).fetchone()[0]
                if missing:
                    raise ValueError("Relationship contains missing dimension keys")
            for ds in config["datasets"]:
                name, key = identifier(ds["id"]), identifier(ds["primary_key"])
                # Administrator-authored SQL only; runtime LLMs cannot alter this.
                db.execute(
                    sql.SQL("CREATE VIEW {} AS {}").format(
                        sql.Identifier(name), sql.SQL(ds["view_sql"])
                    )
                )
                ds["fields"] = [
                    {"name": r[0], "type": r[1]}
                    for r in db.execute(
                        "SELECT column_name,data_type FROM information_schema.columns WHERE table_schema=%s AND table_name=%s ORDER BY ordinal_position",
                        (schema, name),
                    ).fetchall()
                ]
                fields = {f["name"] for f in ds["fields"]}
                if (
                    not set(
                        ds["dimensions"] + ds["filter_fields"] + [ds["time_field"], key]
                    )
                    <= fields
                ):
                    raise ValueError("Semantic fields missing from published view")
                if db.execute(
                    sql.SQL("SELECT COUNT(*) != COUNT(DISTINCT {}) FROM {}").format(
                        sql.Identifier(key), sql.Identifier(name)
                    )
                ).fetchone()[0]:
                    raise ValueError(
                        "Logical view violates declared grain (fanout or null key)"
                    )
            documents = build_documents(config, config_path.parent)
            vectors = EmbeddingClient(retrieval).embed([d["text"] for d in documents])
            db.execute(
                sql.SQL("INSERT INTO {} VALUES (%s,%s,%s,%s,%s,%s,%s,DEFAULT)").format(
                    settings.table("catalog_snapshots")
                ),
                (
                    snapshot_id,
                    schema,
                    Jsonb(profiles),
                    retrieval.embedding_model,
                    retrieval.dimensions,
                    retrieval.embedding_space,
                    len(documents),
                ),
            )
            for ds in config["datasets"]:
                definition = {k: v for k, v in ds.items() if k != "metrics"}
                db.execute(
                    sql.SQL("INSERT INTO {} VALUES (%s,%s,%s)").format(
                        settings.table("semantic_datasets")
                    ),
                    (snapshot_id, ds["id"], Jsonb(definition)),
                )
                for metric_id, metric in ds["metrics"].items():
                    db.execute(
                        sql.SQL("INSERT INTO {} VALUES (%s,%s,%s,%s)").format(
                            settings.table("semantic_metrics")
                        ),
                        (snapshot_id, ds["id"], metric_id, Jsonb(metric)),
                    )
            for index, relationship in enumerate(config.get("relationships", [])):
                db.execute(
                    sql.SQL("INSERT INTO {} VALUES (%s,%s,%s)").format(
                        settings.table("semantic_relationships")
                    ),
                    (snapshot_id, index, Jsonb(relationship)),
                )
            for doc, vector in zip(documents, vectors, strict=True):
                db.execute(
                    sql.SQL(
                        "INSERT INTO {} VALUES (%s,%s,%s,%s,%s,%s,%s::public.vector)"
                    ).format(settings.table("retrieval_documents")),
                    (
                        snapshot_id,
                        doc["document_id"],
                        doc["dataset_id"],
                        doc["kind"],
                        doc["text"],
                        Jsonb(doc["metadata"]),
                        vector_literal(vector),
                    ),
                )
        db.execute(
            sql.SQL(
                "INSERT INTO {} VALUES (%s,%s) ON CONFLICT(catalog_id) DO UPDATE SET snapshot_id=EXCLUDED.snapshot_id"
            ).format(settings.table("catalog_publications")),
            (catalog_id, snapshot_id),
        )
    # Locator only. No authoritative definitions, data or vectors in local JSON.
    pending = root / f"catalog_{uuid.uuid4().hex}.tmp"
    pending.write_text(json.dumps({"catalog_id": catalog_id}), encoding="utf-8")
    pending.replace(root / "catalog.json")
    return SemanticCatalog(root).document


class SemanticCatalog:
    def __init__(self, root: str | Path):
        self.root = Path(root).resolve()
        self.database = DatabaseSettings.from_env()

    @property
    def catalog_id(self):
        return json.loads((self.root / "catalog.json").read_text(encoding="utf-8"))[
            "catalog_id"
        ]

    @property
    def document(self):
        with self.database.connect() as db:
            row = db.execute(
                sql.SQL("""SELECT s.snapshot_id,s.business_schema,s.profiles,s.embedding_model,
                s.embedding_dimensions,s.embedding_space,s.document_count
                FROM {} p JOIN {} s USING(snapshot_id) WHERE p.catalog_id=%s""").format(
                    self.database.table("catalog_publications"),
                    self.database.table("catalog_snapshots"),
                ),
                (self.catalog_id,),
            ).fetchone()
            if not row:
                raise ValueError(
                    "Catalog snapshot has not been published; run prepare_data.py"
                )
            datasets = []
            for ds_id, definition in db.execute(
                sql.SQL(
                    "SELECT dataset_id,definition FROM {} WHERE snapshot_id=%s ORDER BY dataset_id"
                ).format(self.database.table("semantic_datasets")),
                (row[0],),
            ).fetchall():
                metrics = dict(
                    db.execute(
                        sql.SQL(
                            "SELECT metric_id,definition FROM {} WHERE snapshot_id=%s AND dataset_id=%s ORDER BY metric_id"
                        ).format(self.database.table("semantic_metrics")),
                        (row[0], ds_id),
                    ).fetchall()
                )
                datasets.append({**definition, "metrics": metrics})
            relationships = [
                r[0]
                for r in db.execute(
                    sql.SQL(
                        "SELECT definition FROM {} WHERE snapshot_id=%s ORDER BY relationship_id"
                    ).format(self.database.table("semantic_relationships")),
                    (row[0],),
                ).fetchall()
            ]
        return dict(
            zip(
                [
                    "snapshot_id",
                    "business_schema",
                    "profiles",
                    "embedding_model",
                    "embedding_dimensions",
                    "embedding_space",
                    "document_count",
                ],
                row,
            ),
            datasets=datasets,
            relationships=relationships,
        )

    def dataset(self, dataset_id):
        doc = self.document
        for item in doc["datasets"]:
            if item["id"] == dataset_id:
                return {**item, "snapshot_id": doc["snapshot_id"]}
        raise ValueError("Unknown dataset")

    def search(self, query, limit=5):
        return HybridRetriever(self.database).search(query, self.document, limit)
