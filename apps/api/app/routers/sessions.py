from datetime import UTC, datetime

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.errors import api_error
from app.core.rate_limit import turn_rate_limiter
from app.core.security import get_current_user
from app.models.session import PracticeSession
from app.models.turn import Turn
from app.models.user import User
from app.schemas.coach import CoachFeedback
from app.schemas.session import SessionCreate, SessionOut, SessionSummary, TurnCreate, TurnOut
from app.services.coach.provider import get_coach_provider, opening_prompt
from app.services.patterns import record_patterns, top_patterns_for_user
from app.services.usage import assert_under_daily_limit

router = APIRouter(prefix="/api/sessions", tags=["sessions"])

ALLOWED_SCENARIOS = {"interview", "explain_project", "ask_for_raise", "free_talk", "custom"}
MIN_USER_TEXT = 2
MAX_USER_TEXT = 2500


@router.post("", response_model=SessionOut)
def create_session(
    body: SessionCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SessionOut:
    scenario = body.scenario.strip()
    if scenario not in ALLOWED_SCENARIOS:
        raise api_error(
            "invalid_scenario",
            "Pick interview, explain_project, ask_for_raise, free_talk, or custom.",
        )
    if scenario == "custom" and not (body.custom_context or "").strip():
        raise api_error("custom_required", "Describe your situation for a custom scenario.")

    session = PracticeSession(
        user_id=user.id,
        scenario=scenario,
        custom_context=(body.custom_context or None),
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    return SessionOut(
        id=session.id,
        scenario=session.scenario,
        custom_context=session.custom_context,
        opening_prompt=opening_prompt(session.scenario, session.custom_context),
        started_at=session.started_at,
    )


@router.post("/{session_id}/turns", response_model=TurnOut)
def submit_turn(
    session_id: str,
    body: TurnCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TurnOut:
    session = db.get(PracticeSession, session_id)
    if session is None or session.user_id != user.id:
        raise api_error("session_not_found", "That practice session was not found.", status_code=404)
    if session.ended_at is not None:
        raise api_error("session_ended", "This session already ended. Start a new one.")

    turn_rate_limiter.check(user.id)
    assert_under_daily_limit(db, user.id)

    user_text = body.user_text.strip()
    if len(user_text) < MIN_USER_TEXT:
        raise api_error(
            "text_too_short",
            "Say a bit more (at least a couple of words) so Vaani can help.",
        )
    if len(user_text) > MAX_USER_TEXT:
        user_text = user_text[:MAX_USER_TEXT]

    history_turns = list(
        db.scalars(
            select(Turn).where(Turn.session_id == session.id).order_by(Turn.created_at.asc())
        )
    )
    history = [f"User: {t.user_text}\nVaani: {t.coach_reply}" for t in history_turns[-6:]]
    patterns = top_patterns_for_user(db, user.id, limit=5)
    top_tags = [p.tag for p in patterns]

    coach = get_coach_provider()
    feedback = coach.generate_feedback(
        user_text=user_text,
        scenario=session.scenario,
        custom_context=session.custom_context,
        top_patterns=top_tags,
        history=history,
    )

    turn = Turn(
        session_id=session.id,
        user_text=user_text,
        coach_reply=feedback.reply,
        top_fix=feedback.top_fix,
        better_version=feedback.better,
        score_clarity=feedback.scores.clarity,
        score_structure=feedback.scores.structure,
        score_brevity=feedback.scores.brevity,
        score_confidence=feedback.scores.confidence,
        fillers=feedback.fillers,
        patterns=feedback.patterns,
    )
    db.add(turn)
    record_patterns(db, user.id, feedback.patterns)
    db.commit()
    db.refresh(turn)

    return TurnOut(id=turn.id, feedback=feedback)


@router.post("/{session_id}/end", response_model=SessionSummary)
def end_session(
    session_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SessionSummary:
    session = db.get(PracticeSession, session_id)
    if session is None or session.user_id != user.id:
        raise api_error("session_not_found", "That practice session was not found.", status_code=404)

    turns = list(db.scalars(select(Turn).where(Turn.session_id == session.id)))
    session.ended_at = datetime.now(UTC)
    db.commit()

    if not turns:
        return SessionSummary(
            session_id=session.id,
            turn_count=0,
            average_scores={"clarity": 0, "structure": 0, "brevity": 0, "confidence": 0},
            top_patterns=[],
            summary="Session ended before any answers. Start again when you're ready.",
        )

    n = len(turns)
    averages = {
        "clarity": round(sum(t.score_clarity for t in turns) / n, 1),
        "structure": round(sum(t.score_structure for t in turns) / n, 1),
        "brevity": round(sum(t.score_brevity for t in turns) / n, 1),
        "confidence": round(sum(t.score_confidence for t in turns) / n, 1),
    }
    pattern_counts: dict[str, int] = {}
    for t in turns:
        for tag in t.patterns or []:
            pattern_counts[tag] = pattern_counts.get(tag, 0) + 1
    top = sorted(pattern_counts, key=pattern_counts.get, reverse=True)[:3]

    summary = (
        f"You practiced {n} answer(s). Average clarity {averages['clarity']}. "
        + (
            f"Watch for {top[0].replace('_', ' ')} next time."
            if top
            else "Nice consistency — keep the structure habit going."
        )
    )
    return SessionSummary(
        session_id=session.id,
        turn_count=n,
        average_scores=averages,
        top_patterns=top,
        summary=summary,
    )


# Convenience unauthenticated demo endpoint used only in tests / early curl?
# Brief Phase 3 mentioned /turns without auth — we keep auth for production path.
# Provide a lightweight public demo for health of coach contract when needed.

demo_router = APIRouter(prefix="/api", tags=["demo"])


@demo_router.post("/turns/demo", response_model=CoachFeedback)
def demo_turn(body: TurnCreate) -> CoachFeedback:
    """No-auth coach smoke endpoint (uses mock/Anthropic). Does not save data."""
    text = body.user_text.strip()
    if len(text) < MIN_USER_TEXT:
        raise api_error("text_too_short", "Say a bit more so Vaani can help.")
    if len(text) > MAX_USER_TEXT:
        text = text[:MAX_USER_TEXT]
    coach = get_coach_provider()
    return coach.generate_feedback(
        user_text=text,
        scenario="free_talk",
        custom_context=None,
        top_patterns=[],
        history=[],
    )
