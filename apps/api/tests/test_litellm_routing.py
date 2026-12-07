"""LiteLLM routing helpers + coach fallback behavior (mocked Router)."""

from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest
from fastapi import HTTPException

from app.core.config import Settings
from app.services.coach.litellm_provider import LiteLLMCoachProvider
from app.services.coach.routing import (
    PRIMARY_GROUP,
    build_routed_models,
    normalize_model_id,
    parse_fallback_models,
    reset_litellm_router_cache,
)


def test_normalize_model_id_adds_anthropic_prefix() -> None:
    assert normalize_model_id("claude-sonnet-5-5") == "anthropic/claude-sonnet-5-5"
    assert normalize_model_id("openai/gpt-4o-mini") == "openai/gpt-4o-mini"


def test_parse_fallback_models() -> None:
    assert parse_fallback_models("openai/gpt-4o-mini, anthropic/claude-haiku-5-5") == [
        "openai/gpt-4o-mini",
        "anthropic/claude-haiku-5-5",
    ]


def test_build_routed_models_skips_missing_keys() -> None:
    settings = Settings(
        coach_primary_model="anthropic/claude-sonnet-5-5",
        coach_fallback_models="openai/gpt-4o-mini",
        anthropic_api_key="sk-ant-test",
        openai_api_key="",
    )
    routed = build_routed_models(settings)
    assert len(routed) == 1
    assert routed[0].group == PRIMARY_GROUP


def test_build_routed_models_includes_fallback_when_keyed() -> None:
    settings = Settings(
        coach_primary_model="anthropic/claude-sonnet-5-5",
        coach_fallback_models="openai/gpt-4o-mini",
        anthropic_api_key="sk-ant-test",
        openai_api_key="sk-openai-test",
    )
    routed = build_routed_models(settings)
    assert [m.group for m in routed] == [PRIMARY_GROUP, "vaani-fallback-0"]


def test_get_litellm_router_wires_fallbacks() -> None:
    reset_litellm_router_cache()
    settings = Settings(
        coach_primary_model="anthropic/claude-sonnet-5-5",
        coach_fallback_models="openai/gpt-4o-mini",
        anthropic_api_key="sk-ant-test",
        openai_api_key="sk-openai-test",
        coach_num_retries=3,
        coach_timeout_seconds=12,
        coach_cooldown_seconds=45,
        coach_allowed_fails=2,
    )
    fake_router = MagicMock(name="Router")

    with (
        patch("app.services.coach.routing.get_settings", return_value=settings),
        patch("litellm.Router", return_value=fake_router) as router_cls,
    ):
        reset_litellm_router_cache()
        from app.services.coach.routing import get_litellm_router

        get_litellm_router.cache_clear()
        result = get_litellm_router()

    assert result is fake_router
    kwargs = router_cls.call_args.kwargs
    assert kwargs["num_retries"] == 3
    assert kwargs["timeout"] == 12
    assert kwargs["cooldown_time"] == 45
    assert kwargs["allowed_fails"] == 2
    assert kwargs["fallbacks"] == [{PRIMARY_GROUP: ["vaani-fallback-0"]}]
    model_names = [m["model_name"] for m in kwargs["model_list"]]
    assert model_names == [PRIMARY_GROUP, "vaani-fallback-0"]
    reset_litellm_router_cache()


def _fake_response(text: str) -> SimpleNamespace:
    return SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=text))]
    )


VALID_JSON = """
{
  "reply": "Nice start. What is one example?",
  "top_fix": "Lead with your main point.",
  "better": "I led a project that cut support wait time by 20 percent.",
  "scores": {"clarity": 70, "structure": 65, "brevity": 80, "confidence": 72},
  "fillers": [],
  "patterns": []
}
"""


def test_litellm_provider_primary_success() -> None:
    router = MagicMock()
    router.completion.return_value = _fake_response(VALID_JSON)

    with patch(
        "app.services.coach.litellm_provider.get_litellm_router", return_value=router
    ):
        feedback = LiteLLMCoachProvider().generate_feedback(
            user_text="I worked on payments.",
            scenario="interview",
            custom_context=None,
            top_patterns=[],
            history=["User: hi\nVaani: hello?"],
        )

    assert feedback.scores.clarity == 70
    call_kwargs = router.completion.call_args.kwargs
    assert call_kwargs["model"] == PRIMARY_GROUP
    messages = call_kwargs["messages"]
    assert messages[0]["role"] == "system"
    assert "interview" in messages[0]["content"]
    assert "User: hi" in messages[0]["content"]
    assert "I worked on payments." in messages[1]["content"]


def test_litellm_provider_preserves_context_for_fallback_hop() -> None:
    """History/patterns live in the system message passed to Router once per call.

    LiteLLM Router retries/fallbacks reuse that same completion payload, so
    conversation context is preserved when the primary model returns 429.
    """
    router = MagicMock()
    router.completion.return_value = _fake_response(VALID_JSON)
    history = ["User: first answer\nVaani: can you share more?"]

    with patch(
        "app.services.coach.litellm_provider.get_litellm_router", return_value=router
    ):
        LiteLLMCoachProvider().generate_feedback(
            user_text="second answer with context",
            scenario="free_talk",
            custom_context=None,
            top_patterns=["filler_words"],
            history=history,
        )

    messages = router.completion.call_args.kwargs["messages"]
    assert "first answer" in messages[0]["content"]
    assert "filler_words" in messages[0]["content"]
    assert "second answer with context" in messages[1]["content"]


def test_litellm_provider_rate_limit_exhaustion_maps_to_unavailable() -> None:
    router = MagicMock()
    router.completion.side_effect = Exception("RateLimitError: All fallback attempts failed")

    with patch(
        "app.services.coach.litellm_provider.get_litellm_router", return_value=router
    ):
        with pytest.raises(HTTPException) as exc_info:
            LiteLLMCoachProvider().generate_feedback(
                user_text="hello there",
                scenario="free_talk",
                custom_context=None,
                top_patterns=[],
                history=[],
            )

    assert exc_info.value.status_code == 503
    assert exc_info.value.detail["code"] == "coach_unavailable"


def test_litellm_provider_timeout_maps_to_unavailable() -> None:
    router = MagicMock()
    router.completion.side_effect = TimeoutError("provider timed out")

    with patch(
        "app.services.coach.litellm_provider.get_litellm_router", return_value=router
    ):
        with pytest.raises(HTTPException) as exc_info:
            LiteLLMCoachProvider().generate_feedback(
                user_text="hello there",
                scenario="free_talk",
                custom_context=None,
                top_patterns=[],
                history=[],
            )

    assert exc_info.value.detail["code"] == "coach_unavailable"
