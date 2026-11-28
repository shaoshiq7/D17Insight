"""Role factory preserving DATAGEN's existing construction boundary."""

from .hypothesis_agent import HypothesisAgent
from .supervisor_agent import SupervisorAgent
from .search_agent import SearchAgent
from .sql_agent import SQLAgent
from .analysis_agent import AnalysisAgent
from .visualization_agent import VisualizationAgent
from .report_agent import ReportAgent
from .quality_review_agent import QualityReviewAgent
from .note_agent import NoteAgent
from .refiner_agent import RefinerAgent


class AgentFactory:
    def __init__(self, harness):
        self.harness = harness

    def create_agent(self, role):
        mapping = {
            "Hypothesis": HypothesisAgent,
            "Supervisor": SupervisorAgent,
            "Search": SearchAgent,
            "SQL": SQLAgent,
            "Analysis": AnalysisAgent,
            "Visualization": VisualizationAgent,
            "Report": ReportAgent,
            "QualityReview": QualityReviewAgent,
            "NoteTaker": NoteAgent,
            "Refiner": RefinerAgent,
        }
        return mapping[role](self.harness)
