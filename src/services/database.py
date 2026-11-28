"""PostgreSQL connections; business data and semantic authority live in PostgreSQL."""

from __future__ import annotations

import os
import re
from contextlib import contextmanager
from dataclasses import dataclass

import psycopg
from psycopg import sql


@dataclass(frozen=True)
class DatabaseSettings:
    url: str
    query_url: str
    metadata_schema: str = "datagen"

    @classmethod
    def from_env(cls):
        url = os.getenv("DATAGEN_DATABASE_URL", "")
        if not url:
            raise ValueError("Set DATAGEN_DATABASE_URL to a PostgreSQL connection URL")
        schema = os.getenv("DATAGEN_METADATA_SCHEMA", "datagen")
        if not re.fullmatch(r"[a-z][a-z0-9_]{0,39}", schema):
            raise ValueError("Invalid DATAGEN_METADATA_SCHEMA")
        return cls(url, os.getenv("DATAGEN_QUERY_DATABASE_URL") or url, schema)

    def table(self, name):
        return sql.Identifier(self.metadata_schema, name)

    @contextmanager
    def connect(self, *, business_schema=None, readonly=True):
        """Use bounded transactions and server-side cursors at execution call sites."""
        with psycopg.connect(
            self.query_url if business_schema else self.url,
            connect_timeout=10,
            application_name="datagen",
        ) as db:
            if readonly:
                db.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
            db.execute("SET LOCAL statement_timeout = '15s'")
            db.execute("SET LOCAL lock_timeout = '5s'")
            db.execute("SET LOCAL work_mem = '16MB'")
            if business_schema:
                db.execute(
                    sql.SQL("SET LOCAL search_path TO {}, pg_catalog").format(
                        sql.Identifier(business_schema)
                    )
                )
            yield db


def initialize_metadata(db, settings: DatabaseSettings, dimensions: int):
    """Called only by trusted preparation; runtime never creates database objects."""
    ns = sql.Identifier(settings.metadata_schema)
    db.execute("CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA public")
    db.execute(sql.SQL("CREATE SCHEMA IF NOT EXISTS {}").format(ns))
    statements = [
        """CREATE TABLE IF NOT EXISTS {}.catalog_snapshots (
            snapshot_id TEXT PRIMARY KEY, business_schema TEXT NOT NULL UNIQUE,
            profiles JSONB NOT NULL, embedding_model TEXT NOT NULL,
            embedding_dimensions INTEGER NOT NULL, embedding_space TEXT NOT NULL,
            document_count INTEGER NOT NULL, created_at TIMESTAMPTZ DEFAULT now())""",
        """CREATE TABLE IF NOT EXISTS {0}.catalog_publications (
            catalog_id TEXT PRIMARY KEY,
            snapshot_id TEXT NOT NULL REFERENCES {0}.catalog_snapshots(snapshot_id))""",
        """CREATE TABLE IF NOT EXISTS {0}.semantic_datasets (
            snapshot_id TEXT REFERENCES {0}.catalog_snapshots(snapshot_id),
            dataset_id TEXT NOT NULL, definition JSONB NOT NULL,
            PRIMARY KEY(snapshot_id, dataset_id))""",
        """CREATE TABLE IF NOT EXISTS {0}.semantic_metrics (
            snapshot_id TEXT NOT NULL, dataset_id TEXT NOT NULL,
            metric_id TEXT NOT NULL, definition JSONB NOT NULL,
            PRIMARY KEY(snapshot_id, dataset_id, metric_id),
            FOREIGN KEY(snapshot_id, dataset_id)
                REFERENCES {0}.semantic_datasets(snapshot_id, dataset_id))""",
        """CREATE TABLE IF NOT EXISTS {0}.semantic_relationships (
            snapshot_id TEXT REFERENCES {0}.catalog_snapshots(snapshot_id),
            relationship_id INTEGER NOT NULL, definition JSONB NOT NULL,
            PRIMARY KEY(snapshot_id, relationship_id))""",
    ]
    for statement in statements:
        db.execute(sql.SQL(statement).format(ns))
    db.execute(
        sql.SQL("""CREATE TABLE IF NOT EXISTS {0}.retrieval_documents (
            snapshot_id TEXT NOT NULL, document_id TEXT NOT NULL,
            dataset_id TEXT NOT NULL, kind TEXT NOT NULL, body TEXT NOT NULL,
            metadata JSONB NOT NULL, embedding public.vector({1}) NOT NULL,
            PRIMARY KEY(snapshot_id, document_id),
            FOREIGN KEY(snapshot_id, dataset_id)
                REFERENCES {0}.semantic_datasets(snapshot_id, dataset_id))""").format(
            ns, sql.Literal(dimensions)
        )
    )
    # A database schema is one embedding dimensionality. Refuse accidental reuse.
    actual = db.execute(
        """SELECT format_type(a.atttypid,a.atttypmod)
           FROM pg_attribute a JOIN pg_class c ON c.oid=a.attrelid
           JOIN pg_namespace n ON n.oid=c.relnamespace
           WHERE n.nspname=%s AND c.relname='retrieval_documents'
                 AND a.attname='embedding'""",
        (settings.metadata_schema,),
    ).fetchone()[0]
    if actual != f"vector({dimensions})":
        raise ValueError("Embedding dimensions changed; use a new metadata schema")
