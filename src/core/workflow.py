"""DATAGEN graph with SQL/Analysis split and persistent checkpoints."""

from langgraph.graph import END, START, StateGraph
from .state import State
from . import node
from .router import hypothesis_router, supervisor_router, quality_review_router
from .contracts import WORKERS


class WorkflowManager:
    def __init__(self, harness, checkpointer=None, auto_confirm=False):
        self.harness = harness
        graph = StateGraph(State)
        graph.add_node("Hypothesis", lambda s: node.hypothesis_node(s, harness))
        graph.add_node(
            "HumanChoice",
            (lambda s: {"human_action": "continue"})
            if auto_confirm
            else node.human_choice_node,
        )
        graph.add_node("Supervisor", lambda s: node.supervisor_node(s, harness))
        for role in WORKERS:
            graph.add_node(
                role, lambda s, role=role: node.worker_node(s, harness, role)
            )
        graph.add_node("QualityReview", lambda s: node.quality_review_node(s, harness))
        graph.add_node("NoteTaker", lambda s: node.note_agent_node(s, harness))
        graph.add_node("Refiner", lambda s: node.refiner_node(s, harness))
        graph.add_node(
            "HumanReview",
            (lambda s: {"human_action": "end"})
            if auto_confirm
            else node.human_review_node,
        )
        graph.add_edge(START, "Hypothesis")
        graph.add_edge("Hypothesis", "HumanChoice")
        graph.add_conditional_edges(
            "HumanChoice",
            hypothesis_router,
            {r: r for r in ("Hypothesis", "Supervisor")},
        )
        graph.add_conditional_edges(
            "Supervisor",
            supervisor_router,
            {r: r for r in (*WORKERS, "Supervisor", "Refiner")},
        )
        for role in WORKERS:
            graph.add_edge(role, "QualityReview")
        graph.add_conditional_edges(
            "QualityReview",
            quality_review_router,
            {r: r for r in (*WORKERS, "NoteTaker")},
        )
        graph.add_edge("NoteTaker", "Supervisor")
        graph.add_edge("Refiner", "HumanReview")
        graph.add_conditional_edges(
            "HumanReview",
            lambda s: "Supervisor" if s.human_action == "continue" else "END",
            {"Supervisor": "Supervisor", "END": END},
        )
        self.workflow = graph
        self.graph = graph.compile(checkpointer=checkpointer)

    def get_graph(self):
        return self.graph
