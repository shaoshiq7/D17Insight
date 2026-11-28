"""Role-scoped bounded context and versioned background offloading."""

from __future__ import annotations

import hashlib
import json
from concurrent.futures import ThreadPoolExecutor

from ..services.artifacts import ArtifactStore


class ContextManager:
    """Keep canonical state separate from lossy, advisory summaries."""

    def __init__(self, store: ArtifactStore, max_chars: int = 18000):
        self.store, self.max_chars = store, max_chars
        self.pool = ThreadPoolExecutor(
            max_workers=1, thread_name_prefix="artifact-summary"
        )
        self.pending = {}

    def offload(self, payload: dict) -> dict:
        raw = json.dumps(payload, ensure_ascii=False, default=str)
        if len(raw) <= 6000:
            return payload
        ref = self.store.put("tool_output", payload)
        digest = hashlib.sha256(raw.encode()).hexdigest()

        def summarize():
            # Deterministic extractive summary: no extra unmetered LLM call or State mutation.
            return self.store.put(
                "summary",
                {
                    "source_ref": ref,
                    "source_digest": digest,
                    "excerpt": raw[:1500],
                    "truncated": True,
                },
                [ref],
            )

        if len(self.pending) < 16:
            self.pending[ref] = self.pool.submit(summarize)
        return {
            "status": payload.get("status", "success"),
            "artifact_ref": ref,
            "summary": raw[:1200],
            "truncated": True,
            "load_with": "load_artifact",
        }

    def assemble(self, role: str, state: dict) -> dict:
        base = {
            "role": role,
            "user_goal": state.get("user_query"),
            "current_instruction": state.get("current_instruction"),
            "task": state.get("current_task"),
            "invocation_reason": state.get("invocation_reason", "new_task"),
            "open_issues": state.get("open_issues", [])[-8:],
            "data_requests": state.get("data_requests", [])[-8:],
        }
        if role in {
            "Supervisor",
            "NoteTaker",
            "Report",
            "Refiner",
            "QualityReview",
            "Analysis",
        }:
            base["verified_findings"] = state.get("findings", [])[-16:]
        if role in {
            "Supervisor",
            "SQL",
            "Search",
            "QualityReview",
            "Analysis",
            "Visualization",
            "Report",
            "Refiner",
        }:
            base["available_refs"] = state.get("artifact_refs", [])[-20:]
        if (
            role in {"QualityReview", "NoteTaker", "Supervisor"}
            or state.get("invocation_reason") == "revision"
        ):
            base["last_output"] = state.get("last_output")
            base["review"] = state.get("current_review")
        if role in {"Supervisor", "NoteTaker"}:
            base["tasks"] = state.get("tasks", [])[-12:]
        base["previous_summary"] = state.get("task_summary", "")[:1500]
        base["ready_summaries"] = []
        for ref, future in list(self.pending.items()):
            if future.done():
                try:
                    base["ready_summaries"].append(
                        {"source_ref": ref, "summary_ref": future.result()}
                    )
                except Exception as exc:
                    self.store.event(
                        "summary_error", {"source_ref": ref, "error": str(exc)}
                    )
                del self.pending[ref]
        encoded = json.dumps(base, default=str, ensure_ascii=False)
        # Conservative UTF-8-byte budget is used, not a misleading exact token estimate.
        if len(encoded.encode()) > self.max_chars:
            base["last_output"] = {
                "summary": "Load current output by reference",
                "output_refs": state.get("last_output", {}).get("output_refs", []),
            }
            base["tasks"] = [
                {"id": t["id"], "status": t["status"]}
                for t in state.get("tasks", [])[-8:]
            ]
            base["verified_findings"] = state.get("findings", [])[-4:]
        if (
            len(json.dumps(base, default=str, ensure_ascii=False).encode())
            > self.max_chars
        ):
            raise ValueError("Required context exceeds budget; clarify or split task")
        self.store.event("context", base)
        return base

    def close(self):
        self.pool.shutdown(wait=True)
