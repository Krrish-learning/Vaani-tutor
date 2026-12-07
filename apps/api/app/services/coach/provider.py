"""CoachProvider interface + mock and LiteLLM-backed implementations."""

from __future__ import annotations

import logging
import re
from abc import ABC, abstractmethod

from app.core.config import get_settings
from app.schemas.coach import CoachFeedback, Scores
from app.services.coach.routing import has_litellm_credentials
from app.services.scoring import detect_fillers

logger = logging.getLogger("vaani.coach")


class CoachProvider(ABC):
    @abstractmethod
    def generate_feedback(
        self,
        *,
        user_text: str,
        scenario: str,
        custom_context: str | None,
        top_patterns: list[str],
        history: list[str],
    ) -> CoachFeedback:
        raise NotImplementedError


class MockCoachProvider(CoachProvider):
    """Heuristic coach so the product works without an API key."""

    def generate_feedback(
        self,
        *,
        user_text: str,
        scenario: str,
        custom_context: str | None,
        top_patterns: list[str],
        history: list[str],
    ) -> CoachFeedback:
        text = user_text.strip()
        words = text.split()
        fillers = detect_fillers(text)
        patterns: list[str] = []

        if fillers:
            patterns.append("filler_words")
        if len(words) > 60:
            patterns.append("overlong_sentences")
        elif len(words) > 40 and text.count(".") < 2:
            patterns.append("rambling")
        if re.search(r"\b(maybe|i think|probably|sort of)\b", text, re.I):
            patterns.append("hedging_too_much")
        if re.search(r"[\u0900-\u097F]|hai na|yaar|matlab", text, re.I):
            patterns.append("hinglish_phrasing")

        patterns = patterns[:2]
        clarity = 78 if len(words) >= 8 else 55
        structure = 70 if "." in text or "," in text else 58
        brevity = 85 if len(words) < 45 else 60
        confidence = 65 if "hedging_too_much" in patterns else 80
        if fillers:
            clarity -= 8
            confidence -= 5

        if "hinglish_phrasing" in patterns:
            top_fix = "Keep your meaning, but say the next answer in clear English."
            better = (
                "I want to improve how clearly I explain my ideas at work, "
                "especially in meetings and interviews."
            )
        elif fillers:
            top_fix = "Drop filler words and pause instead — it sounds more confident."
            better = re.sub(
                r"\b(um|uh|like|you know|basically|actually|sort of|kind of|i mean)\b[, ]*",
                "",
                text,
                flags=re.I,
            ).strip()
            better = re.sub(r"\s+", " ", better)
        elif "hedging_too_much" in patterns:
            top_fix = "Say your point directly once, without maybe or I think."
            better = re.sub(
                r"\b(maybe|i think|probably|sort of|kind of)\b[, ]*",
                "",
                text,
                flags=re.I,
            ).strip()
            better = better[:1].upper() + better[1:] if better else text
        else:
            top_fix = "Lead with your main point in the first sentence."
            better = text if len(words) >= 5 else "I can explain this clearly in a few short sentences."

        if not better:
            better = text

        progress_note = ""
        if top_patterns and not any(p in patterns for p in top_patterns):
            progress_note = f" Nice progress on {top_patterns[0].replace('_', ' ')}."

        reply = (
            f"Good — I heard your point.{progress_note} "
            f"Can you give one concrete example from a real situation?"
        )
        if scenario == "interview":
            reply = (
                f"Thanks, that helps me understand your background.{progress_note} "
                "What result are you most proud of in that work?"
            )
        elif scenario == "ask_for_raise":
            reply = (
                f"Clear ask so far.{progress_note} "
                "What impact from the last six months supports this?"
            )

        return CoachFeedback(
            reply=reply.strip(),
            top_fix=top_fix,
            better=better,
            scores=Scores(
                clarity=max(0, min(100, clarity)),
                structure=max(0, min(100, structure)),
                brevity=max(0, min(100, brevity)),
                confidence=max(0, min(100, confidence)),
            ),
            fillers=fillers,
            patterns=patterns,
        )


def get_coach_provider() -> CoachProvider:
    settings = get_settings()
    if has_litellm_credentials(settings):
        # Lazy import keeps mock-only installs light and avoids circular imports.
        from app.services.coach.litellm_provider import LiteLLMCoachProvider

        return LiteLLMCoachProvider()
    return MockCoachProvider()


SCENARIO_OPENERS: dict[str, str] = {
    "interview": "Let's practice an interview. Tell me about a recent project you worked on.",
    "explain_project": "Explain your project to me as if I am a new teammate. What does it do?",
    "ask_for_raise": "You are asking your manager for a raise. How would you open that conversation?",
    "free_talk": "Free talk — share one idea you care about today. What's on your mind?",
    "custom": "I'm ready for your situation. How would you start?",
}


def opening_prompt(scenario: str, custom_context: str | None) -> str:
    if scenario == "custom" and custom_context:
        return f"Let's practice this: {custom_context}. How would you begin?"
    return SCENARIO_OPENERS.get(scenario, SCENARIO_OPENERS["free_talk"])
