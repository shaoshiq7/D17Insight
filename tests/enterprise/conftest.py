from pathlib import Path
import hashlib
import json
import os
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import pytest
import psycopg
from psycopg import sql as pgsql
from src.services.semantic import prepare
from src.services.tools import BusinessTools

REPO = Path(__file__).resolve().parents[2]


@pytest.fixture
def unit_tools(tmp_path, monkeypatch):
    """Runtime/Artifact tests do not need or pretend to run a database server."""
    monkeypatch.setenv(
        "DATAGEN_DATABASE_URL", "postgresql://localhost/datagen_unit_unused"
    )
    monkeypatch.setattr(
        "src.services.semantic.SemanticCatalog.document",
        property(lambda self: {"snapshot_id": "unit"}),
    )
    return BusinessTools(tmp_path, "test-run", allow_python=True)


@pytest.fixture
def mock_retrieval_api(monkeypatch):
    """Explicit fake model HTTP service, including across the real MCP process."""
    requests = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            requests.append((self.path, body))
            if self.path == "/embeddings":
                data = []
                for i, text in enumerate(body["input"]):
                    digest = hashlib.sha256(text.encode()).digest()
                    data.append(
                        {"index": i, "embedding": [(b + 1) / 256 for b in digest[:8]]}
                    )
                response = {"data": data}
            elif self.path == "/rerank":
                response = {
                    "results": [
                        {"index": i, "relevance_score": 1 / (i + 1)}
                        for i in range(body["top_n"])
                    ]
                }
            else:
                self.send_error(404)
                return
            payload = json.dumps(response).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}"
    for key, value in {
        "DATAGEN_EMBEDDING_URL": base + "/embeddings",
        "DATAGEN_EMBEDDING_API_KEY": "test-only",
        "DATAGEN_EMBEDDING_MODEL": "test-fake-embedding",
        "DATAGEN_EMBEDDING_DIMENSIONS": "8",
        "DATAGEN_RERANK_URL": base + "/rerank",
        "DATAGEN_RERANK_API_KEY": "test-only",
        "DATAGEN_RERANK_MODEL": "test-fake-reranker",
    }.items():
        monkeypatch.setenv(key, value)
    try:
        yield requests
    finally:
        server.shutdown()
        thread.join(timeout=5)
        server.server_close()


@pytest.fixture
def postgres(monkeypatch, mock_retrieval_api):
    dsn = os.getenv("DATAGEN_TEST_DATABASE_URL")
    if not dsn:
        pytest.skip(
            "Real PostgreSQL+pgvector requires DATAGEN_TEST_DATABASE_URL (dedicated *_test database)"
        )
    from psycopg.conninfo import conninfo_to_dict

    if not conninfo_to_dict(dsn).get("dbname", "").endswith("_test"):
        raise ValueError("Integration tests require a dedicated database named *_test")
    namespace = "test_" + uuid.uuid4().hex
    monkeypatch.setenv("DATAGEN_DATABASE_URL", dsn)
    monkeypatch.setenv("DATAGEN_QUERY_DATABASE_URL", dsn)
    monkeypatch.setenv("DATAGEN_METADATA_SCHEMA", namespace)
    try:
        yield namespace
    finally:
        # Drop only schemas created by this fixture in the explicit test database.
        with psycopg.connect(dsn, connect_timeout=5) as db:
            if db.execute(
                "SELECT 1 FROM information_schema.tables WHERE table_schema=%s AND table_name='catalog_snapshots'",
                (namespace,),
            ).fetchone():
                schemas = db.execute(
                    pgsql.SQL(
                        "SELECT business_schema FROM {}.catalog_snapshots"
                    ).format(pgsql.Identifier(namespace))
                ).fetchall()
                for (name,) in schemas:
                    if not name.startswith("business_"):
                        raise AssertionError("Unexpected test schema")
                    db.execute(
                        pgsql.SQL("DROP SCHEMA {} CASCADE").format(
                            pgsql.Identifier(name)
                        )
                    )
            db.execute(
                pgsql.SQL("DROP SCHEMA IF EXISTS {} CASCADE").format(
                    pgsql.Identifier(namespace)
                )
            )


@pytest.fixture
def tools(tmp_path, postgres):
    prepare(REPO / "config/semantic/sales.yaml", tmp_path)
    return BusinessTools(tmp_path, "test-run", allow_python=True)


@pytest.fixture
def spec():
    return {
        "dataset_id": "sales_orders",
        "semantic_version": "1",
        "metrics": ["payment_gmv"],
        "dimensions": ["payment_month"],
        "filters": {"region_id": "east"},
        "start": "2026-08-01",
        "end": "2026-10-01",
        "time_field": "paid_at",
    }


@pytest.fixture
def sql():
    return "SELECT payment_month, SUM(paid_amount) AS payment_gmv FROM sales_orders WHERE paid_at >= '2026-08-01' AND paid_at < '2026-10-01' AND region_id = 'east' AND status = 'PAID' GROUP BY payment_month ORDER BY payment_month"
