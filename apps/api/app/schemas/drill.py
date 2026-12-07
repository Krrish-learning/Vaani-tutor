from datetime import datetime

from pydantic import BaseModel


class DrillOut(BaseModel):
    id: str
    pattern_tag: str
    prompt_text: str
    created_at: datetime
    completed_at: datetime | None

    model_config = {"from_attributes": True}


class DrillGenerateRequest(BaseModel):
    pattern_tag: str | None = None
