from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.coach import CoachFeedback


class SessionCreate(BaseModel):
    scenario: str = Field(
        description="interview | explain_project | ask_for_raise | free_talk | custom"
    )
    custom_context: str | None = Field(default=None, max_length=500)


class SessionOut(BaseModel):
    id: str
    scenario: str
    custom_context: str | None
    opening_prompt: str
    started_at: datetime

    model_config = {"from_attributes": True}


class TurnCreate(BaseModel):
    user_text: str = Field(min_length=1, max_length=4000)


class TurnOut(BaseModel):
    id: str
    feedback: CoachFeedback


class SessionSummary(BaseModel):
    session_id: str
    turn_count: int
    average_scores: dict[str, float]
    top_patterns: list[str]
    summary: str
