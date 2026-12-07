from datetime import UTC, datetime

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.errors import api_error
from app.core.security import get_current_user
from app.models.drill import Drill
from app.models.user import User
from app.schemas.coach import ALLOWED_PATTERNS
from app.schemas.drill import DrillGenerateRequest, DrillOut
from app.services.patterns import drill_prompt_for, top_patterns_for_user

router = APIRouter(prefix="/api/drills", tags=["drills"])


@router.post("/generate", response_model=DrillOut)
def generate_drill(
    body: DrillGenerateRequest | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DrillOut:
    body = body or DrillGenerateRequest()
    tag = (body.pattern_tag or "").strip()
    if tag:
        if tag not in ALLOWED_PATTERNS:
            raise api_error("invalid_pattern", "That pattern tag is not supported.")
    else:
        tops = top_patterns_for_user(db, user.id, limit=1)
        if not tops:
            raise api_error(
                "no_patterns",
                "Practice a few answers first so Vaani can spot a habit to drill.",
            )
        tag = tops[0].tag

    drill = Drill(user_id=user.id, pattern_tag=tag, prompt_text=drill_prompt_for(tag))
    db.add(drill)
    db.commit()
    db.refresh(drill)
    return DrillOut.model_validate(drill)


@router.post("/{drill_id}/complete", response_model=DrillOut)
def complete_drill(
    drill_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DrillOut:
    drill = db.get(Drill, drill_id)
    if drill is None or drill.user_id != user.id:
        raise api_error("drill_not_found", "That drill was not found.", status_code=404)
    if drill.completed_at is None:
        drill.completed_at = datetime.now(UTC)
        db.commit()
        db.refresh(drill)
    return DrillOut.model_validate(drill)
