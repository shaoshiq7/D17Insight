"""Run-wide budgets, including failed model/tool attempts."""

from dataclasses import dataclass
import time


@dataclass
class Policy:
    max_nodes: int = 80
    max_model_calls: int = 120
    max_tool_calls: int = 100
    max_internal_steps: int = 8
    max_task_attempts: int = 3
    max_revisions: int = 2
    max_seconds: int = 900


class Budget:
    def __init__(self, policy: Policy, store):
        self.policy, self.store = policy, store
        past = [e for e in store.events() if e["kind"] == "budget"]
        self.counts = {"nodes": 0, "model_calls": 0, "tool_calls": 0}
        for event in past:
            self.counts[event["payload"]["kind"]] += 1
        starts = [e for e in store.events() if e["kind"] == "run_started"]
        self.started = starts[0]["payload"]["epoch"] if starts else time.time()
        if not starts:
            store.event("run_started", {"epoch": self.started})

    def consume(self, kind: str):
        if time.time() - self.started > self.policy.max_seconds:
            raise TimeoutError("Run wall-time budget exhausted")
        self.counts[kind] += 1
        self.store.event("budget", {"kind": kind})
        if self.counts[kind] > getattr(self.policy, f"max_{kind}"):
            raise RuntimeError(f"Run {kind} budget exhausted")
