from typing import Literal

from pydantic import BaseModel


class HumanFeedback(BaseModel):
    case_id: str
    reviewer_id: str
    review_status: str
    failure_category: str
    affected_agent: str
    missing_tool: str
    evidence_reference: str
    correction: str
    severity: Literal["low", "medium", "high"]
    memory_candidate: bool
