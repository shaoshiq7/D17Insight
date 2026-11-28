"""Application lifecycle: persistent graph, MCP owner and shared harness."""

from pathlib import Path
import json
import uuid
import re
import sqlite3
from dotenv import load_dotenv

from .agents.factory import AgentFactory
from .core.checkpoint import open_checkpoint
from .core.language_models import LanguageModelManager
from .core.state import create_initial_state
from .core.workflow import WorkflowManager
from .runtime.demo import DemoModel
from .runtime.harness import Harness
from .runtime.policy import Policy
from .runtime.transport import BusinessMCPManager
from .services.artifacts import ArtifactStore
from .services.semantic import SemanticCatalog

ROLES = (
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
)


class MultiAgentSystem:
    def __init__(
        self,
        root="data/research",
        run_id=None,
        demo=False,
        allow_python=False,
        auto_confirm=False,
        models=None,
    ):
        load_dotenv()
        self.root = Path(root).resolve()
        if not (self.root / "catalog.json").exists():
            raise FileNotFoundError(
                "Run prepare_data.py before starting the agent system"
            )
        self.run_id = run_id or uuid.uuid4().hex
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", self.run_id):
            raise ValueError(
                "run-id must contain 1-80 letters, digits, underscores or hyphens"
            )
        self.store = ArtifactStore(self.root, self.run_id)
        self.snapshot_id = SemanticCatalog(self.root).document["snapshot_id"]
        if models is None:
            lm = LanguageModelManager()
            models = {
                role: DemoModel(role) if demo else lm.create_model(role)
                for role in ROLES
            }
        locks = self.root / "locks"
        locks.mkdir(exist_ok=True)
        self.run_lock = sqlite3.connect(locks / f"{self.run_id}.sqlite", timeout=0)
        try:
            self.run_lock.execute("BEGIN EXCLUSIVE")
            self.manager = BusinessMCPManager(self.root, self.run_id, allow_python)
        except Exception:
            self.run_lock.close()
            raise
        try:
            import yaml

            settings = yaml.safe_load(
                (
                    Path(__file__).resolve().parents[1] / "config/runtime.yaml"
                ).read_text()
            )
            self.harness = Harness(self.manager, self.store, models, Policy(**settings))
            self.factory = AgentFactory(self.harness)
            self.agents = {role: self.factory.create_agent(role) for role in ROLES}
            self.harness.agents = self.agents
            self.connection, saver = open_checkpoint(self.root)
            self.workflow_manager = WorkflowManager(self.harness, saver, auto_confirm)
        except Exception:
            self.manager.close()
            self.run_lock.close()
            raise

    def run(self, user_input=None, resume=False):
        graph = self.workflow_manager.get_graph()
        config = {"configurable": {"thread_id": self.run_id}, "recursion_limit": 400}
        if resume and not graph.get_state(config).values:
            raise ValueError("No checkpoint exists for this run-id")
        if not resume and graph.get_state(config).values:
            raise ValueError("Run-id already exists; use --resume or a new run-id")
        state = graph.invoke(
            None
            if resume
            else {
                **create_initial_state(user_input or "", self.run_id),
                "snapshot_id": self.snapshot_id,
            },
            config,
        )
        out = self.root / "deliveries" / self.run_id
        out.mkdir(parents=True, exist_ok=True)
        if state.get("delivery_ref"):
            report = self.store.get(state["delivery_ref"], "report")
            chart_links = []
            for ref in state.get("artifact_refs", []):
                if ref.startswith("chart_"):
                    chart = self.store.get(ref, "chart")
                    if "svg" in chart:
                        name = ref + ".svg"
                        (out / name).write_text(chart["svg"], encoding="utf-8")
                        chart_links.append(f"![Chart]({name})")
            text = report["markdown"] + (
                "\n\n## Charts\n\n" + "\n\n".join(chart_links) if chart_links else ""
            )
            if state["task_status"] != "completed":
                text = (
                    f"**Run status: {state['task_status']}; this is a partial delivery.**\n\n"
                    + text
                )
            (out / "report.md").write_text(text, encoding="utf-8")
        (out / "state.json").write_text(
            json.dumps(state, default=str, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        self.store.event(
            "run_outcome",
            {
                "task_status": state["task_status"],
                "delivery_ref": state.get("delivery_ref"),
            },
        )
        return state

    def close(self):
        try:
            self.harness.close()
        finally:
            try:
                self.manager.close()
            finally:
                self.connection.close()
                self.run_lock.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
