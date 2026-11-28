"""Canonical durable state; external objects and full tables stay outside it."""

from typing import Annotated, Any
from langchain_core.messages import BaseMessage, HumanMessage
from langgraph.graph.message import add_messages
from pydantic import BaseModel, ConfigDict, Field


class State(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    messages: Annotated[list[BaseMessage], add_messages] = Field(default_factory=list)
    run_id: str = ""
    snapshot_id: str = ""
    user_query: str = ""
    hypothesis: str = ""
    current_instruction: str = ""
    next_workflow_step: str = ""
    current_task: dict[str, Any] = Field(default_factory=dict)
    tasks: list[dict] = Field(default_factory=list)
    artifact_refs: list[str] = Field(default_factory=list)
    findings: list[dict] = Field(default_factory=list)
    data_requests: list[dict] = Field(default_factory=list)
    open_issues: list[dict] = Field(default_factory=list)
    last_output: dict = Field(default_factory=dict)
    current_review: dict = Field(default_factory=dict)
    review_target: str = ""
    last_active_agent: str = ""
    task_summary: str = ""
    invocation_reason: str = "new_task"
    step_count: int = 0
    revision_count: int = 0
    state_revision: int = 0
    task_status: str = "running"
    delivery_ref: str = ""
    failure_history: list[dict] = Field(default_factory=list)
    round_id: int = 0
    human_action: str = ""
    required_roles: list[str] = Field(
        default_factory=lambda: ["Search", "SQL", "Analysis", "Visualization", "Report"]
    )


def create_initial_state(user_input: str, run_id: str = "default") -> dict:
    return {
        "run_id": run_id,
        "user_query": user_input,
        "current_instruction": user_input,
        "messages": [HumanMessage(content=user_input)],
    }
