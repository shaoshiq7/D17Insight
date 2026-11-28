"""Legacy import alias; the active graph uses Supervisor exclusively."""

from .supervisor_agent import SupervisorAgent

ProcessAgent = SupervisorAgent
