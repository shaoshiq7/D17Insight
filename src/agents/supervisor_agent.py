"""Supervisor role using the shared runtime harness."""

from .base import BaseAgent


class SupervisorAgent(BaseAgent):
    role = "Supervisor"
