import json
import pytest
from langchain_core.messages import AIMessage
from src.core.contracts import AgentOutput
from src.core.node import quality_review_node, supervisor_node, note_agent_node
from src.core.state import State
from src.runtime.harness import Harness
from src.runtime.policy import Policy


@pytest.fixture
def tools(unit_tools):
    return unit_tools


class Manager:
    def discover_tools(self):
        return []

    def call_tool(self, *args):
        raise AssertionError("No tool execution should occur")


class NoToolsModel:
    def bind_tools(self, tools):
        return self

    def invoke(self, messages):
        return AIMessage(
            content=json.dumps(
                {"summary": "SQL completed without any real query", "output_refs": []}
            )
        )


def test_llm_claim_without_execution_receipt_rejected(tools):
    harness = Harness(
        Manager(), tools.store, {"SQL": NoToolsModel()}, Policy(max_internal_steps=2)
    )
    try:
        try:
            harness.run("SQL", State(user_query="query").model_dump())
        except RuntimeError as exc:
            assert "internal budget" in str(exc)
        else:
            raise AssertionError("False completion accepted")
        assert harness.budget.counts["model_calls"] == 2
    finally:
        harness.close()


def test_tool_permission_denied_before_dispatch(tools):
    harness = Harness(Manager(), tools.store, {}, Policy())
    try:
        result = harness.call_tool("SQL", "execute_python_analysis", {})
        assert result["error_type"] == "tool_not_allowed"
    finally:
        harness.close()


def test_search_repair_uses_review_note_supervisor_path(tools):
    from test_runtime import HarnessStub

    task = {
        "id": "query",
        "role": "SQL",
        "instruction": "query",
        "input_refs": [],
        "status": "running",
        "attempt": 1,
    }
    s = State(
        current_task=task,
        tasks=[task],
        review_target="SQL",
        last_output=AgentOutput(
            status="blocked", summary="upstream_spec_error", suggested_owner="Search"
        ).model_dump(),
    )
    reviewed = quality_review_node(
        s, HarnessStub(tools.store, AgentOutput(summary="Replan", verdict="replan"))
    )
    s = State(**{**s.model_dump(), **reviewed})
    noted = note_agent_node(
        s,
        HarnessStub(
            tools.store,
            AgentOutput(summary="Query blocked; Search must repair specification"),
        ),
    )
    s = State(**{**s.model_dump(), **noted})
    routed = supervisor_node(
        s,
        HarnessStub(
            tools.store,
            AgentOutput(
                summary="Repair definitions",
                next_workflow_step="Search",
                current_instruction="Repair time field",
            ),
        ),
    )
    assert routed["next_workflow_step"] == "Search"
    assert routed["current_task"]["repair_task_id"] == "query"
    assert routed["tasks"][0]["status"] == "blocked"


def test_finding_value_must_have_evidence(tools):
    ref = tools.store.put("calculation", {"values": {"growth_rate": -0.2}})
    result = tools.run_review_checks(
        [ref], [{"evidence_refs": [ref], "values": {"growth_rate": -0.25}}]
    )
    assert not result["passed"]


def test_archive_reload_is_bounded_and_complete(tools):
    text = "A" * 10000
    ref = tools.store.put("log", {"text": text})
    parts, offset = [], 0
    while True:
        result = tools.load_artifact(ref, offset=offset, limit=5)["content"]
        parts.append(result["json_text_chunk"])
        if result["next_offset"] is None:
            break
        offset = result["next_offset"]
    assert json.loads("".join(parts)) == {"text": text}
