from pydantic import BaseModel, Field
from typing import Literal, Optional
from datetime import datetime, timezone
import uuid


class EpisodicMemory(BaseModel):

    memory_id: str = Field(
        default_factory=lambda: str(uuid.uuid4())
    )

    source_trace_id: str

    category: str

    situation: str

    observations: list[str] = Field(
        default_factory=list
    )

    actions: list[str] = Field(
        default_factory=list
    )

    evidence_features: dict = Field(
        default_factory=dict
    )

    decision: str

    outcome: Literal[
        "verified_success",
        "verified_failure",
        "unknown"
    ] = "unknown"

    lesson: Optional[str] = None

    policy_version: Optional[str] = None

    duration_seconds: float

    memory_status: Literal[
        "pending_review",
        "active",
        "archived"
    ] = "pending_review"

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
