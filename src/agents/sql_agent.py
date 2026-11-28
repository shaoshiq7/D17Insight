"""SQL role using the shared runtime harness."""

from .base import BaseAgent


class SQLAgent(BaseAgent):
    role = "SQL"
