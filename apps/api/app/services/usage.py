"""Daily turn cost-control checks."""

from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.errors import api_error
from app.models.session import PracticeSession
from app.models.turn import Turn


def assert_under_daily_limit(db: Session, user_id: str) -> None:
    settings = get_settings()
    start = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0)
    count = db.scalar(
        select(func.count(Turn.id))
        .join(PracticeSession, Turn.session_id == PracticeSession.id)
        .where(PracticeSession.user_id == user_id, Turn.created_at >= start)
    )
    if (count or 0) >= settings.daily_turn_limit:
        raise api_error(
            "daily_limit",
            f"You've reached today's practice limit ({settings.daily_turn_limit} answers). Come back tomorrow.",
            status_code=429,
        )


def practice_streak_days(db: Session, user_id: str) -> int:
    """Count consecutive calendar days with at least one turn, ending today or yesterday."""
    rows = db.scalars(
        select(Turn.created_at)
        .join(PracticeSession, Turn.session_id == PracticeSession.id)
        .where(PracticeSession.user_id == user_id)
        .order_by(Turn.created_at.desc())
    )
    days = sorted({dt.astimezone(UTC).date() for dt in rows if dt is not None}, reverse=True)
    if not days:
        return 0

    today = datetime.now(UTC).date()
    if days[0] not in {today, today - timedelta(days=1)}:
        return 0

    streak = 1
    for prev, curr in zip(days, days[1:]):
        if prev - curr == timedelta(days=1):
            streak += 1
        else:
            break
    return streak
