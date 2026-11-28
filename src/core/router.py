"""Deterministic routing preserves the DATAGEN review-record-supervise pattern."""

from .contracts import WORKERS


def attr(state, name, default=None):
    return (
        state.get(name, default)
        if isinstance(state, dict)
        else getattr(state, name, default)
    )


def hypothesis_router(state):
    return "Hypothesis" if attr(state, "human_action") == "regenerate" else "Supervisor"


def supervisor_router(state):
    choice = attr(state, "next_workflow_step")
    if choice == "FINISH" or attr(state, "task_status") in {
        "failed",
        "partial",
        "needs_clarification",
    }:
        return "Refiner"
    return choice if choice in WORKERS else "Supervisor"


def quality_review_router(state):
    review = attr(state, "current_review", {})
    if review.get("verdict") == "revise" and attr(
        state, "revision_count", 0
    ) <= review.get("max_revisions", 2):
        target = attr(state, "review_target")
        if target in WORKERS:
            return target
    return "NoteTaker"
