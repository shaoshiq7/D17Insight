from pathlib import Path
import pytest
from src.services.semantic import prepare
from src.system import MultiAgentSystem
from src.core.state import create_initial_state

REPO = Path(__file__).resolve().parents[2]


@pytest.mark.timeout(90)
def test_real_mcp_graph_and_restart(tmp_path, postgres, mock_retrieval_api):
    prepare(REPO / "config/semantic/sales.yaml", tmp_path)
    with MultiAgentSystem(
        tmp_path, "integration", demo=True, auto_confirm=True
    ) as system:
        definitions = system.manager.discover_tools()
        assert {"validate_sql", "execute_sql", "compare_periods"} <= {
            t["name"] for t in definitions
        }
        result = system.run("Compare total and channel sales, chart and report")
        assert result["task_status"] == "completed"
        assert {f["id"] for f in result["findings"]} == {"total", "channel"}
        assert all(f["verified"] for f in result["findings"])
        values = {
            key: value
            for finding in result["findings"]
            for key, value in finding["values"].items()
        }
        assert values == {"growth_rate": -0.2, "search_contribution": 0.75}
        assert len(result["tasks"]) == 8
        assert all(r["status"] == "fulfilled" for r in result["data_requests"])
        assert (tmp_path / "deliveries/integration/report.md").is_file()
        assert {path for path, body in mock_retrieval_api} == {"/embeddings", "/rerank"}
    with MultiAgentSystem(
        tmp_path, "integration", demo=True, auto_confirm=True
    ) as system:
        restored = system.run(resume=True)
        assert restored["delivery_ref"] == result["delivery_ref"]
        assert len(restored["tasks"]) == 8


@pytest.mark.timeout(90)
def test_resume_between_worker_and_review(tmp_path, postgres):
    prepare(REPO / "config/semantic/sales.yaml", tmp_path)
    config = {"configurable": {"thread_id": "interrupted"}, "recursion_limit": 400}
    with MultiAgentSystem(
        tmp_path, "interrupted", demo=True, auto_confirm=True
    ) as system:
        graph = system.workflow_manager.graph
        partial = graph.invoke(
            create_initial_state("Analyze sales and chart", "interrupted"),
            config,
            interrupt_after=["SQL"],
        )
        assert partial["review_target"] == "SQL"
        assert graph.get_state(config).next == ("QualityReview",)
    with MultiAgentSystem(
        tmp_path, "interrupted", demo=True, auto_confirm=True
    ) as system:
        result = system.run(resume=True)
        assert result["task_status"] == "completed"
        assert len(result["tasks"]) == 8
