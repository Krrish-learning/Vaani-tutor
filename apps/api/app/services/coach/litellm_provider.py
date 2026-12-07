"""CoachProvider backed by LiteLLM Router (multi-provider + fallbacks)."""

from __future__ import annotations

import logging
from typing import Any

from app.core.config import get_settings
from app.core.errors import api_error
from app.schemas.coach import CoachFeedback
from app.services.coach.parser import REPAIR_INSTRUCTION, try_parse_or_none
from app.services.coach.prompts import build_system_prompt, wrap_user_text
from app.services.coach.provider import CoachProvider
from app.services.coach.routing import PRIMARY_GROUP, get_litellm_router

logger = logging.getLogger("vaani.coach")


def _extract_text(response: Any) -> str:
    try:
        content = response.choices[0].message.content
    except (AttributeError, IndexError, KeyError, TypeError) as exc:
        raise ValueError("LiteLLM response missing message content") from exc
    if content is None:
        raise ValueError("LiteLLM response content was empty")
    if isinstance(content, list):
        # Some providers return content blocks.
        parts: list[str] = []
        for block in content:
            if isinstance(block, dict) and block.get("type") == "text":
                parts.append(str(block.get("text", "")))
            else:
                parts.append(str(block))
        return "\n".join(p for p in parts if p).strip()
    return str(content).strip()


class LiteLLMCoachProvider(CoachProvider):
    """Uses LiteLLM Router so rate limits / timeouts can fall over to other models."""

    def _call(self, system: str, user_content: str) -> str:
        settings = get_settings()
        router = get_litellm_router()
        # Same messages on every attempt — conversation context is preserved on fallback.
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": user_content},
        ]
        try:
            response = router.completion(
                model=PRIMARY_GROUP,
                messages=messages,
                max_tokens=settings.max_tokens_per_call,
            )
            return _extract_text(response)
        except Exception as exc:
            # Never log user speech text.
            logger.exception("LiteLLM coach call failed: %s", type(exc).__name__)
            raise api_error(
                "coach_unavailable",
                "The coach could not answer right now. Providers may be rate-limited or down — try again shortly.",
                status_code=503,
            ) from None

    def generate_feedback(
        self,
        *,
        user_text: str,
        scenario: str,
        custom_context: str | None,
        top_patterns: list[str],
        history: list[str],
    ) -> CoachFeedback:
        system = build_system_prompt(scenario, custom_context, top_patterns, history)
        user_content = wrap_user_text(user_text)

        raw = self._call(system, user_content)
        parsed = try_parse_or_none(raw)
        if parsed is not None:
            return parsed

        # One schema-repair retry (same Router path, so fallbacks still apply).
        repair_user = (
            f"{user_content}\n\n{REPAIR_INSTRUCTION}\nPrevious output:\n{raw[:1500]}"
        )
        try:
            raw2 = self._call(system, repair_user)
            parsed2 = try_parse_or_none(raw2)
            if parsed2 is not None:
                return parsed2
        except Exception:
            logger.exception("LiteLLM coach repair call failed")

        raise api_error(
            "coach_invalid_output",
            "The coach reply was unclear. Please send your answer again.",
            status_code=502,
        )
