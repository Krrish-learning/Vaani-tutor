"""Pattern tracking across sessions."""

from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.pattern import PatternStat
from app.models.turn import Turn
from app.schemas.coach import ALLOWED_PATTERNS


def record_patterns(db: Session, user_id: str, tags: list[str]) -> None:
    now = datetime.now(UTC)
    for tag in tags:
        if tag not in ALLOWED_PATTERNS:
            continue
        stat = db.scalar(
            select(PatternStat).where(PatternStat.user_id == user_id, PatternStat.tag == tag)
        )
        if stat is None:
            db.add(
                PatternStat(
                    user_id=user_id,
                    tag=tag,
                    count=1,
                    first_seen_at=now,
                    last_seen_at=now,
                )
            )
        else:
            stat.count += 1
            stat.last_seen_at = now


def top_patterns_for_user(db: Session, user_id: str, limit: int = 5) -> list[PatternStat]:
    return list(
        db.scalars(
            select(PatternStat)
            .where(PatternStat.user_id == user_id)
            .order_by(PatternStat.count.desc())
            .limit(limit)
        )
    )


def recent_count_7d(db: Session, user_id: str, tag: str) -> int:
    from app.models.session import PracticeSession

    cutoff = datetime.now(UTC) - timedelta(days=7)
    turns = db.scalars(
        select(Turn)
        .join(PracticeSession, Turn.session_id == PracticeSession.id)
        .where(PracticeSession.user_id == user_id, Turn.created_at >= cutoff)
    )
    count = 0
    for turn in turns:
        if tag in (turn.patterns or []):
            count += 1
    return count


DRILL_PROMPTS: dict[str, str] = {
    "missing_articles": "Describe your last project in 3 sentences. Use a/an/the where a listener needs them.",
    "rambling": "Answer in exactly 3 short sentences: what you did, why it mattered, what you learned.",
    "filler_words": "Introduce yourself without um, uh, like, or you know. Pause instead of filling.",
    "tense_mixing": "Tell one story from last week. Stay in past tense the whole way.",
    "hinglish_phrasing": "Explain your weekend plans in clear English only. Keep the same meaning.",
    "weak_openings": "Start with your main point in the first sentence, then give one reason.",
    "no_structure": "Use this shape: point → reason → example. Talk about a skill you want to improve.",
    "hedging_too_much": "Say one confident opinion about remote work. Avoid maybe/I think/probably.",
    "wrong_prepositions": "Describe how you prepare for interviews. Watch in/on/at/for.",
    "overlong_sentences": "Rewrite this idea in two short sentences: why clear speaking helps careers.",
}


def drill_prompt_for(tag: str) -> str:
    return DRILL_PROMPTS.get(
        tag,
        f"Practice avoiding the habit '{tag}'. Speak for 30 seconds with one clear main point.",
    )
