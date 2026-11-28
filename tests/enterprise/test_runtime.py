import pytest
from src.core.contracts import AgentOutput
from src.core.node import quality_review_node, note_agent_node, supervisor_node
from src.core.router import quality_review_router
from src.core.state import State
from src.runtime.context import ContextManager
from src.runtime.policy import Budget, Policy


@pytest.fixture
def tools(unit_tools):
    return unit_tools


class HarnessStub:
    def __init__(self, store, output):
        self.store, self.output, self.policy = store, output, Policy()

    def run(self, role, state):
        return self.output

    def call_tool(self, role, name, arguments):
        return {"status": "success", "passed": True}


def state():
    task = {
        "id": "t1",
        "role": "SQL",
        "instruction": "query",
        "input_refs": [],
        "status": "running",
        "attempt": 1,
    }
    return State(current_task=task, tasks=[task], review_target="SQL")


def test_upstream_error_replans_not_sql_revision(tools):
    s = state()
    s.last_output = AgentOutput(
        status="blocked", summary="upstream_spec_error", suggested_owner="Search"
    ).model_dump()
    update = quality_review_node(
        s, HarnessStub(tools.store, AgentOutput(summary="pass", verdict="pass"))
    )
    assert update["current_review"]["verdict"] == "replan"
    assert update["open_issues"][0]["owner"] == "Search"
    assert quality_review_router({**s.model_dump(), **update}) == "NoteTaker"


def test_review_failure_never_approves(tools):
    s = state()
    s.last_output = AgentOutput(summary="query complete").model_dump()
    review = quality_review_node(
        s, HarnessStub(tools.store, AgentOutput(status="failed", summary="timeout"))
    )
    assert review["current_review"]["verdict"] == "replan"


def test_bad_note_cannot_clear_issues_or_complete_task(tools):
    s = state()
    s.open_issues = [
        {"task_id": "t1", "owner": "Search", "message": "bad specification"}
    ]
    s.last_output = AgentOutput(status="blocked", summary="blocked").model_dump()
    s.current_review = {"verdict": "replan"}
    out = note_agent_node(
        s,
        HarnessStub(
            tools.store,
            AgentOutput(
                summary="Everything completed", highlight_finding_ids=["invented"]
            ),
        ),
    )
    assert out["tasks"][0]["status"] == "blocked"
    assert out["open_issues"] == s.open_issues
    assert out["task_summary"] == ""


def test_finish_without_report_is_partial(tools):
    out = supervisor_node(
        state(),
        HarnessStub(
            tools.store, AgentOutput(summary="done", next_workflow_step="FINISH")
        ),
    )
    assert out["task_status"] == "partial"


def test_context_role_and_revision(tools):
    context = ContextManager(tools.store)
    s = State(
        user_query="goal",
        current_instruction="fix SQL",
        invocation_reason="revision",
        open_issues=[{"message": "use paid_at"}],
        findings=[{"id": "f1"}],
    ).model_dump()
    try:
        sql = context.assemble("SQL", s)
        report = context.assemble("Report", s)
        assert sql["invocation_reason"] == "revision"
        assert sql["open_issues"][0]["message"] == "use paid_at"
        assert "verified_findings" not in sql
        assert report["verified_findings"] == [{"id": "f1"}]
        payload = {"status": "success", "text": "x" * 10000}
        offloaded = context.offload(payload)
        assert tools.store.get(offloaded["artifact_ref"]) == payload
    finally:
        context.close()


def test_budget_counts_failures_and_persists(tools):
    budget = Budget(Policy(max_model_calls=1), tools.store)
    budget.consume("model_calls")
    with pytest.raises(RuntimeError):
        budget.consume("model_calls")
    restored = Budget(Policy(max_model_calls=1), tools.store)
    assert restored.counts["model_calls"] == 2
