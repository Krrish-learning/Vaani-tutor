from collections import defaultdict
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.security import get_current_user
from app.models.session import PracticeSession
from app.models.turn import Turn
from app.models.user import User
from app.schemas.progress import PatternTrend, ProgressOut, ScorePoint
from app.services.patterns import recent_count_7d, top_patterns_for_user
from app.services.usage import practice_streak_days

router = APIRouter(prefix="/api", tags=["progress"])


@router.get("/progress", response_model=ProgressOut)
def get_progress(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProgressOut:
    cutoff = datetime.now(UTC) - timedelta(days=30)
    turns = list(
        db.scalars(
            select(Turn)
            .join(PracticeSession, Turn.session_id == PracticeSession.id)
            .where(PracticeSession.user_id == user.id, Turn.created_at >= cutoff)
            .order_by(Turn.created_at.asc())
        )
    )

    by_day: dict[str, list[Turn]] = defaultdict(list)
    for turn in turns:
        day = turn.created_at.astimezone(UTC).date().isoformat()
        by_day[day].append(turn)

    score_trends: list[ScorePoint] = []
    for day in sorted(by_day):
        day_turns = by_day[day]
        n = len(day_turns)
        score_trends.append(
            ScorePoint(
                date=day,
                clarity=round(sum(t.score_clarity for t in day_turns) / n, 1),
                structure=round(sum(t.score_structure for t in day_turns) / n, 1),
                brevity=round(sum(t.score_brevity for t in day_turns) / n, 1),
                confidence=round(sum(t.score_confidence for t in day_turns) / n, 1),
            )
        )

    patterns = top_patterns_for_user(db, user.id, limit=5)
    top: list[PatternTrend] = []
    for stat in patterns:
        recent = recent_count_7d(db, user.id, stat.tag)
        older = max(stat.count - recent, 0)
        if recent < older / 2 and older > 0:
            trend = "improving"
        elif recent > older and recent > 0:
            trend = "rising"
        else:
            trend = "stable"
        top.append(
            PatternTrend(
                tag=stat.tag,
                count=stat.count,
                recent_count_7d=recent,
                trend=trend,
            )
        )

    return ProgressOut(
        streak_days=practice_streak_days(db, user.id),
        score_trends=score_trends,
        top_patterns=top,
    )
