"""Transactional, run-scoped immutable artifacts and execution receipts."""

from __future__ import annotations

import hashlib
import json
import sqlite3
import uuid
from pathlib import Path
from typing import Any


class ArtifactStore:
    """Persist payloads in SQLite so references never precede durable writes."""

    def __init__(self, root: str | Path, run_id: str):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.run_id = run_id
        self.path = self.root / "artifacts.sqlite"
        with self.connect() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS artifacts(
                    id TEXT PRIMARY KEY, run TEXT NOT NULL, kind TEXT NOT NULL,
                    payload TEXT NOT NULL, parents TEXT NOT NULL, digest TEXT NOT NULL,
                    valid INTEGER NOT NULL DEFAULT 1, created TEXT DEFAULT CURRENT_TIMESTAMP);
                CREATE TABLE IF NOT EXISTS receipts(
                    run TEXT, request TEXT, fingerprint TEXT, response TEXT,
                    PRIMARY KEY(run,request));
                CREATE TABLE IF NOT EXISTS events(
                    seq INTEGER PRIMARY KEY AUTOINCREMENT, run TEXT, kind TEXT,
                    payload TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP);
            """)

    def connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.path, timeout=30)
        db.execute("PRAGMA journal_mode=WAL")
        return db

    def put(self, kind: str, payload: Any, parents: list[str] | None = None) -> str:
        """Save immutable JSON; validate parents and scope before committing."""
        parents = parents or []
        for parent in parents:
            self.get(parent)
        encoded = json.dumps(payload, ensure_ascii=False, allow_nan=False, default=str)
        ref = f"{kind}_{uuid.uuid4().hex}"
        with self.connect() as db:
            db.execute(
                "INSERT INTO artifacts(id,run,kind,payload,parents,digest) VALUES(?,?,?,?,?,?)",
                (
                    ref,
                    self.run_id,
                    kind,
                    encoded,
                    json.dumps(parents),
                    hashlib.sha256(encoded.encode()).hexdigest(),
                ),
            )
        return ref

    def get(self, ref: str, kind: str | None = None) -> Any:
        """Reject missing, foreign, invalidated or transitively stale artifacts."""
        with self.connect() as db:
            row = db.execute(
                "SELECT kind,payload,parents,valid FROM artifacts WHERE id=? AND run=?",
                (ref, self.run_id),
            ).fetchone()
        if row is None:
            raise PermissionError("Unknown artifact or foreign run")
        if not row[3] or (kind and row[0] != kind):
            raise ValueError("Invalidated artifact or unexpected kind")
        for parent in json.loads(row[2]):
            self.get(parent)
        return json.loads(row[1])

    def invalidate(self, ref: str) -> None:
        """Invalidate a source; descendants become unreadable through lineage."""
        with self.connect() as db:
            changed = db.execute(
                "UPDATE artifacts SET valid=0 WHERE id=? AND run=?", (ref, self.run_id)
            ).rowcount
        if not changed:
            raise PermissionError("Unknown artifact")

    def depends_on(self, ref: str, ancestor: str) -> bool:
        """Check immutable provenance, not merely whether both references exist."""
        self.get(ref)
        with self.connect() as db:
            parents = json.loads(
                db.execute(
                    "SELECT parents FROM artifacts WHERE id=? AND run=?",
                    (ref, self.run_id),
                ).fetchone()[0]
            )
        return ref == ancestor or any(
            self.depends_on(parent, ancestor) for parent in parents
        )

    def event(self, kind: str, payload: Any) -> int:
        with self.connect() as db:
            cursor = db.execute(
                "INSERT INTO events(run,kind,payload) VALUES(?,?,?)",
                (self.run_id, kind, json.dumps(payload, default=str)),
            )
            return int(cursor.lastrowid)

    def events(self, after: int = 0) -> list[dict]:
        with self.connect() as db:
            rows = db.execute(
                "SELECT seq,kind,payload FROM events WHERE run=? AND seq>? ORDER BY seq",
                (self.run_id, after),
            ).fetchall()
        return [{"seq": r[0], "kind": r[1], "payload": json.loads(r[2])} for r in rows]

    def receipt(
        self, request_id: str, fingerprint: str, response: dict | None = None
    ) -> dict | None:
        """Prevent replay with changed arguments; retain completed operation results."""
        with self.connect() as db:
            row = db.execute(
                "SELECT fingerprint,response FROM receipts WHERE run=? AND request=?",
                (self.run_id, request_id),
            ).fetchone()
            if row:
                if row[0] != fingerprint:
                    raise ValueError("Request ID reused with different arguments")
                return json.loads(row[1])
            if response is not None:
                db.execute(
                    "INSERT INTO receipts VALUES(?,?,?,?)",
                    (self.run_id, request_id, fingerprint, json.dumps(response)),
                )
        return None
