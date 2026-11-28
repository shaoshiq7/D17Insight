"""Strict contracts shared by agents, tools and deterministic review."""

from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field

Role = Literal[
    "Hypothesis",
    "Supervisor",
    "Search",
    "SQL",
    "Analysis",
    "Visualization",
    "Report",
    "QualityReview",
    "NoteTaker",
    "Refiner",
]
WORKERS = ("Search", "SQL", "Analysis", "Visualization", "Report")


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class QuerySpec(StrictModel):
    dataset_id: str
    semantic_version: str
    metrics: list[str] = Field(min_length=1)
    dimensions: list[str] = Field(default_factory=list)
    filters: dict[str, Any] = Field(default_factory=dict)
    start: str
    end: str
    time_field: str = "paid_at"


class Finding(StrictModel):
    id: str
    description: str
    evidence_refs: list[str] = Field(min_length=1)
    values: dict[str, float] = Field(default_factory=dict)
    verified: bool = False


class Task(StrictModel):
    id: str
    role: Role
    instruction: str
    input_refs: list[str] = Field(default_factory=list)
    status: Literal["pending", "running", "blocked", "completed", "failed"] = "pending"
    attempt: int = 0


class AgentOutput(StrictModel):
    status: Literal["success", "need_more_data", "blocked", "failed"] = "success"
    summary: str
    output_refs: list[str] = Field(default_factory=list)
    findings: list[Finding] = Field(default_factory=list)
    data_requests: list[dict] = Field(default_factory=list)
    next_workflow_step: (
        Literal["Search", "SQL", "Analysis", "Visualization", "Report", "FINISH"] | None
    ) = None
    current_instruction: str = ""
    input_refs: list[str] = Field(default_factory=list)
    verdict: Literal["pass", "revise", "replan"] | None = None
    issues: list[str] = Field(default_factory=list)
    suggested_owner: Role | None = None
    highlight_finding_ids: list[str] = Field(default_factory=list)
    resume_task_id: str | None = None
