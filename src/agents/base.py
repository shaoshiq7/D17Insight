"""DATAGEN role facade; the shared Harness owns actual execution."""

from __future__ import annotations


class BaseAgent:
    role = ""

    def __init__(self, harness):
        self.harness = harness

    def invoke(self, state):
        return self.harness.run(self.role, state)
