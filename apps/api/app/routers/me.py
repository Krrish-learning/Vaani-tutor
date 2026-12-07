from fastapi import APIRouter, Depends
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.security import get_current_user
from app.models.drill import Drill
from app.models.pattern import PatternStat
from app.models.session import PracticeSession
from app.models.turn import Turn
from app.models.user import User
from app.schemas.auth import UserOut

router = APIRouter(prefix="/api", tags=["me"])


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)) -> UserOut:
    return UserOut.model_validate(user)


@router.delete("/me/data")
def delete_my_data(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Remove everything for this user (privacy)."""
    session_ids = list(
        db.scalars(select(PracticeSession.id).where(PracticeSession.user_id == user.id))
    )
    if session_ids:
        db.execute(delete(Turn).where(Turn.session_id.in_(session_ids)))
    db.execute(delete(PracticeSession).where(PracticeSession.user_id == user.id))
    db.execute(delete(PatternStat).where(PatternStat.user_id == user.id))
    db.execute(delete(Drill).where(Drill.user_id == user.id))
    db.delete(user)
    db.commit()
    return {"status": "deleted", "message": "All your Vaani data has been removed."}
