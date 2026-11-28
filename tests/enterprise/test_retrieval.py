"""Contract tests with explicit fake models; no model-quality claims."""

from contextlib import contextmanager
from pathlib import Path

import pytest
import yaml

from src.services.database import DatabaseSettings, initialize_metadata
from src.services.query import validate_spec_definition, validate_sql_tree
from src.services.retrieval import (
    EmbeddingClient,
    HybridRetriever,
    RerankClient,
    RetrievalError,
    RetrievalSettings,
    reciprocal_rank_fusion,
    tokenize,
)
from src.services.semantic import build_documents, csv_table


@pytest.fixture
def settings():
    return RetrievalSettings(
        "https://unused/embeddings",
        "secret-e",
        "embed",
        2,
        "https://unused/rerank",
        "secret-r",
        "rerank",
    )


@pytest.fixture
def config():
    cfg = yaml.safe_load(
        (Path(__file__).resolve().parents[2] / "config/semantic/sales.yaml").read_text(
            encoding="utf-8"
        )
    )
    cfg["datasets"][0]["fields"] = [
        {"name": name, "type": "text"}
        for name in cfg["datasets"][0]["field_descriptions"]
    ]
    return cfg


def test_rrf_rewards_agreement_and_counts_each_document_once():
    ranked = reciprocal_rank_fusion([["a", "b", "b"], ["c", "b"]])
    assert ranked[0] == ("b", 2 / 62)
    assert dict(ranked)["a"] == 1 / 61


def test_embedding_respects_response_indices(monkeypatch, settings):
    monkeypatch.setattr(
        "src.services.retrieval.post_json",
        lambda *args: {
            "data": [
                {"index": 1, "embedding": [0, 1]},
                {"index": 0, "embedding": [1, 0]},
            ]
        },
    )
    assert EmbeddingClient(settings).embed(["a", "b"]) == [[1, 0], [0, 1]]


@pytest.mark.parametrize(
    "data",
    [
        [{"index": 1, "embedding": [1, 0]}],
        [{"index": 0, "embedding": [1]}],
        [{"index": 0, "embedding": [float("nan"), 1]}],
        [{"index": 0, "embedding": [0, 0]}],
        [],
    ],
)
def test_malformed_embedding_fails_closed(monkeypatch, settings, data):
    monkeypatch.setattr(
        "src.services.retrieval.post_json", lambda *args: {"data": data}
    )
    with pytest.raises(RetrievalError):
        EmbeddingClient(settings).embed(["a"])


@pytest.mark.parametrize(
    "rows",
    [
        [{"index": 3, "relevance_score": 1}],
        [{"index": 0, "relevance_score": float("nan")}],
        [{"index": True, "relevance_score": 1}],
        [],
    ],
)
def test_malformed_rerank_does_not_silently_fall_back(monkeypatch, settings, rows):
    monkeypatch.setattr(
        "src.services.retrieval.post_json", lambda *args: {"results": rows}
    )
    with pytest.raises(RetrievalError):
        RerankClient(settings).rank("q", ["a", "b"], 1)


def test_rerank_must_not_repeat_candidate(monkeypatch, settings):
    monkeypatch.setattr(
        "src.services.retrieval.post_json",
        lambda *args: {
            "results": [
                {"index": 0, "relevance_score": 1},
                {"index": 0, "relevance_score": 0.5},
            ]
        },
    )
    with pytest.raises(RetrievalError):
        RerankClient(settings).rank("q", ["a", "b"], 2)


def test_hybrid_pipeline_groups_chunks_and_obeys_reranker(monkeypatch, settings):
    rows = [
        ("a1", "sales", "dataset", "sales revenue 成交额 地区 渠道", {}),
        ("a2", "sales", "field", "sales revenue channel 渠道", {}),
        ("b1", "refund", "business_document", "refund revenue 退款业务知识", {}),
    ]
    calls = []

    class Result:
        def __init__(self, rows):
            self.rows = rows

        def fetchall(self):
            return self.rows

    class Database:
        table = DatabaseSettings("unused", "unused").table

        @contextmanager
        def connect(self):
            yield self

        def execute(self, statement, args):
            text = statement.as_string()
            calls.append((text, args))
            return Result([("b1",), ("a2",), ("a1",)] if "OPERATOR" in text else rows)

    retriever = HybridRetriever(Database(), settings)
    monkeypatch.setattr(retriever.embedding, "embed", lambda texts: [[1, 0]])

    def rerank(query, documents, top_n):
        assert (
            len(documents) == 2
        )  # Two datasets, not three duplicate chunk candidates.
        target = next(i for i, text in enumerate(documents) if "退款业务知识" in text)
        return [(target, 0.99)]

    monkeypatch.setattr(retriever.reranker, "rank", rerank)
    snapshot = {
        "snapshot_id": "current",
        "embedding_space": settings.embedding_space,
        "document_count": 3,
        "datasets": [
            {"id": "sales", "description": "authoritative sales description"},
            {"id": "refund", "description": "authoritative refund description"},
        ],
    }
    result = retriever.search("revenue", snapshot, 1)
    assert result[0]["id"] == "refund"
    assert result[0]["description"] == "authoritative refund description"
    assert result[0]["retrieval_pipeline"] == ["embedding", "bm25", "rrf", "rerank"]
    assert "snapshot_id=%s" in calls[0][0] and calls[0][1] == ("current",)
    assert "OPERATOR(public.<=>)" in calls[1][0]


def test_embedding_space_change_requires_reindex(settings):
    retriever = HybridRetriever(None, settings)
    with pytest.raises(RetrievalError, match="changed"):
        retriever.search("sales", {"embedding_space": "old"})


def test_index_contains_business_knowledge_and_verified_queries(config):
    documents = build_documents(config, Path("."))
    assert {d["kind"] for d in documents} == {
        "dataset",
        "field",
        "metric",
        "dimension",
        "business_document",
        "verified_query",
    }
    assert all(d["dataset_id"] == "sales_orders" for d in documents)
    metric_text = next(d["text"] for d in documents if d["kind"] == "metric")
    assert "SUM(" not in metric_text  # Formula authority stays in semantic_metrics.
    query = next(d for d in documents if d["kind"] == "verified_query")
    assert query["metadata"]["semantic_version"] == "1"
    assert "支付日期" in "\n".join(d["text"] for d in documents)


def test_verified_query_requires_provenance_and_canonical_validation(config):
    config["verified_queries"][0]["sql"] = "DROP TABLE orders"
    with pytest.raises(ValueError):
        build_documents(config, Path("."))
    config["verified_queries"][0].pop("reviewed_by")
    with pytest.raises(ValueError, match="reviewed_by"):
        build_documents(config, Path("."))


@pytest.mark.parametrize(
    "change",
    [
        lambda q: "DROP TABLE orders",
        lambda q: q + "; SELECT 1",
        lambda q: q.replace("sales_orders", "orders"),
        lambda q: q.replace("sales_orders", "public.sales_orders"),
        lambda q: q.replace("SUM(paid_amount)", "SUM(paid_amount)*2"),
        lambda q: q.replace("status = 'PAID'", "status = 'PENDING'"),
        lambda q: q.replace("region_id = 'east'", "region_id = 'east' OR 1=1"),
        lambda q: q.replace(
            "FROM sales_orders", "FROM sales_orders JOIN orders USING(order_id)"
        ),
        lambda q: q + " LIMIT 10001",
    ],
)
def test_postgres_sql_policy_without_database(config, change):
    item = config["verified_queries"][0]
    spec = validate_spec_definition(item["spec"], config["datasets"][0])
    with pytest.raises(Exception):
        validate_sql_tree(spec, config["datasets"][0], change(item["sql"]))


def test_filter_constraints_come_from_semantic_config(config):
    ds = config["datasets"][0]
    spec = config["verified_queries"][0]["spec"]
    with pytest.raises(ValueError, match="constraint"):
        validate_spec_definition(
            {**spec, "filters": {"region_id": "invented-region"}}, ds
        )
    with pytest.raises(ValueError, match="type"):
        validate_spec_definition({**spec, "filters": {"region_id": 123}}, ds)


def test_csv_inference_and_chinese_tokenization(tmp_path):
    path = tmp_path / "input.csv"
    path.write_text("id,amount,paid_at,note\nO1,12.50,2026-09-01,\n", encoding="utf-8")
    cols, types, rows = csv_table(path)
    assert types == ["TEXT", "NUMERIC(38,10)", "DATE", "TEXT"]
    assert rows[0][-1] is None
    assert "成交" in tokenize("成交额 payment_gmv")


def test_metadata_ddl_contains_separate_authority_and_vector_tables():
    statements = []

    class DB:
        def execute(self, statement, args=None):
            statements.append(
                statement.as_string() if hasattr(statement, "as_string") else statement
            )
            return self

        def fetchone(self):
            return ("vector(2)",)

    initialize_metadata(DB(), DatabaseSettings("unused", "unused"), 2)
    combined = "\n".join(statements)
    for table in [
        "semantic_datasets",
        "semantic_metrics",
        "semantic_relationships",
        "retrieval_documents",
    ]:
        assert table in combined
    assert "public.vector(2)" in combined
