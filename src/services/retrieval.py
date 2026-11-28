"""Metadata-only retrieval: dense + BM25 -> RRF -> model reranking."""

from __future__ import annotations

import hashlib
import math
import os
import re
from dataclasses import dataclass

import httpx
from psycopg import sql
from rank_bm25 import BM25Okapi


class RetrievalError(RuntimeError):
    """Fail visibly rather than pretending a partial pipeline is full retrieval."""


def required(name):
    value = os.getenv(name, "")
    if not value:
        raise ValueError(f"Set {name}; hybrid retrieval requires embedding and rerank")
    return value


@dataclass(frozen=True)
class RetrievalSettings:
    embedding_url: str
    embedding_key: str
    embedding_model: str
    dimensions: int
    rerank_url: str
    rerank_key: str
    rerank_model: str
    recall_k: int = 40
    rerank_k: int = 20
    rrf_k: int = 60

    @classmethod
    def from_env(cls):
        item = cls(
            required("DATAGEN_EMBEDDING_URL"),
            required("DATAGEN_EMBEDDING_API_KEY"),
            required("DATAGEN_EMBEDDING_MODEL"),
            int(required("DATAGEN_EMBEDDING_DIMENSIONS")),
            required("DATAGEN_RERANK_URL"),
            required("DATAGEN_RERANK_API_KEY"),
            required("DATAGEN_RERANK_MODEL"),
        )
        if not 1 <= item.dimensions <= 16000:
            raise ValueError("Invalid embedding dimensionality")
        return item

    @property
    def embedding_space(self):
        # A new endpoint/model/dimensionality must rebuild a new snapshot.
        text = f"{self.embedding_url}|{self.embedding_model}|{self.dimensions}"
        return hashlib.sha256(text.encode()).hexdigest()


def post_json(url, key, payload):
    try:
        with httpx.Client(timeout=30, follow_redirects=False) as client:
            response = client.post(
                url, headers={"Authorization": f"Bearer {key}"}, json=payload
            )
            response.raise_for_status()
            return response.json()
    except (httpx.HTTPError, ValueError):
        # Do not put credentials, request bodies, or provider response bodies in logs.
        raise RetrievalError(
            "Retrieval model request failed; check endpoint and credentials"
        ) from None


class EmbeddingClient:
    def __init__(self, settings):
        self.settings = settings

    def embed(self, texts):
        if not texts:
            return []
        output = []
        for start in range(0, len(texts), 32):
            batch = texts[start : start + 32]
            body = post_json(
                self.settings.embedding_url,
                self.settings.embedding_key,
                {"model": self.settings.embedding_model, "input": batch},
            )
            try:
                entries = sorted(body["data"], key=lambda row: row["index"])
                if [row["index"] for row in entries] != list(range(len(batch))):
                    raise ValueError()
                for row in entries:
                    vector = [float(v) for v in row["embedding"]]
                    if (
                        len(vector) != self.settings.dimensions
                        or not all(math.isfinite(v) for v in vector)
                        or not any(vector)
                    ):
                        raise ValueError()
                    output.append(vector)
            except (KeyError, TypeError, ValueError):
                raise RetrievalError(
                    "Malformed embedding response or dimension mismatch"
                ) from None
        return output


class RerankClient:
    def __init__(self, settings):
        self.settings = settings

    def rank(self, query, documents, top_n):
        """Cohere-style /rerank contract; the URL is explicit, never guessed."""
        body = post_json(
            self.settings.rerank_url,
            self.settings.rerank_key,
            {
                "model": self.settings.rerank_model,
                "query": query,
                "documents": documents,
                "top_n": top_n,
            },
        )
        try:
            rows = body["results"]
            seen, output = set(), []
            if len(rows) != top_n:
                raise ValueError()
            for row in rows:
                index, score = row["index"], float(row["relevance_score"])
                if (
                    type(index) is not int
                    or not 0 <= index < len(documents)
                    or index in seen
                    or not math.isfinite(score)
                ):
                    raise ValueError()
                seen.add(index)
                output.append((index, score))
            return sorted(output, key=lambda pair: (-pair[1], pair[0]))
        except (KeyError, TypeError, ValueError):
            raise RetrievalError("Malformed rerank response") from None


def tokenize(text):
    """English tokens plus Chinese unigrams/bigrams; no business row data."""
    text = text.lower()
    tokens = re.findall(r"[a-z0-9_]+", text)
    for run in re.findall(r"[\u3400-\u9fff]+", text):
        tokens.extend(run)
        tokens.extend(run[i : i + 2] for i in range(len(run) - 1))
    return tokens or ["<empty>"]


def vector_literal(vector):
    if not vector or not all(math.isfinite(float(v)) for v in vector):
        raise ValueError("Invalid vector")
    return "[" + ",".join(str(float(v)) for v in vector) + "]"


def reciprocal_rank_fusion(rankings, k=60):
    scores = {}
    for ranking in rankings:
        for rank, document_id in enumerate(dict.fromkeys(ranking), start=1):
            scores[document_id] = scores.get(document_id, 0) + 1 / (k + rank)
    return sorted(scores.items(), key=lambda pair: (-pair[1], pair[0]))


class HybridRetriever:
    def __init__(self, database, settings=None):
        self.database = database
        self.settings = settings or RetrievalSettings.from_env()
        self.embedding = EmbeddingClient(self.settings)
        self.reranker = RerankClient(self.settings)

    def search(self, query, snapshot, limit=5):
        if not query.strip() or len(query) > 4000:
            raise ValueError("Search query must contain 1-4000 characters")
        if snapshot["embedding_space"] != self.settings.embedding_space:
            raise RetrievalError(
                "Embedding model/endpoint changed; prepare the catalog again"
            )
        vector = self.embedding.embed([query])[0]
        table = self.database.table("retrieval_documents")
        with self.database.connect() as db:
            # Corpus text and vectors share the exact snapshot and document IDs.
            rows = db.execute(
                sql.SQL("""SELECT document_id,dataset_id,kind,body,metadata FROM {}
                    WHERE snapshot_id=%s ORDER BY document_id LIMIT 50001""").format(
                    table
                ),
                (snapshot["snapshot_id"],),
            ).fetchall()
            if len(rows) > 50000:
                raise RetrievalError(
                    "Metadata corpus exceeds local BM25 budget; partition catalog"
                )
            if len(rows) != snapshot["document_count"] or not rows:
                raise RetrievalError("Retrieval corpus is missing or incomplete")
            dense = db.execute(
                sql.SQL("""SELECT document_id FROM {} WHERE snapshot_id=%s
                    ORDER BY embedding OPERATOR(public.<=>) %s::public.vector,
                             document_id LIMIT %s""").format(table),
                (
                    snapshot["snapshot_id"],
                    vector_literal(vector),
                    self.settings.recall_k,
                ),
            ).fetchall()
        documents = {
            r[0]: {
                "document_id": r[0],
                "dataset_id": r[1],
                "kind": r[2],
                "text": r[3],
                "metadata": r[4],
            }
            for r in rows
        }
        ids = list(documents)
        bm25 = BM25Okapi([tokenize(documents[i]["text"]) for i in ids])
        lexical_scores = bm25.get_scores(tokenize(query))
        lexical = sorted(range(len(ids)), key=lambda i: (-lexical_scores[i], ids[i]))[
            : self.settings.recall_k
        ]
        fused = reciprocal_rank_fusion(
            [[ids[i] for i in lexical], [r[0] for r in dense]], self.settings.rrf_k
        )
        # Group by dataset before reranking: multiple chunks must not consume all slots.
        candidates = {}
        for doc_id, score in fused:
            doc = documents[doc_id]
            item = candidates.setdefault(
                doc["dataset_id"], {"rrf_score": score, "evidence": []}
            )
            if len(item["evidence"]) < 3:
                item["evidence"].append(doc)
        selected = list(candidates.items())[: self.settings.rerank_k]
        texts = [
            "\n\n".join(doc["text"] for doc in item["evidence"]) for _, item in selected
        ]
        top_n = min(max(1, min(int(limit), 10)), len(selected))
        ranked = self.reranker.rank(query, texts, top_n)
        definitions = {d["id"]: d for d in snapshot["datasets"]}
        return [
            {
                "id": selected[i][0],
                "description": definitions[selected[i][0]]["description"],
                "score": score,
                "rrf_score": selected[i][1]["rrf_score"],
                "evidence": selected[i][1]["evidence"],
                "retrieval_pipeline": ["embedding", "bm25", "rrf", "rerank"],
            }
            for i, score in ranked
        ]
