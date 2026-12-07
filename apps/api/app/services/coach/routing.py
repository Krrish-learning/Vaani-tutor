"""Build a LiteLLM Router from env-configured primary + fallback models."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from functools import lru_cache

from app.core.config import Settings, get_settings

logger = logging.getLogger("vaani.coach")

# Logical Router group names (not provider model ids).
PRIMARY_GROUP = "vaani-primary"
FALLBACK_GROUP_PREFIX = "vaani-fallback"


@dataclass(frozen=True)
class RoutedModel:
    group: str
    model_id: str
    api_key: str


def normalize_model_id(model_id: str, default_provider: str = "anthropic") -> str:
    """Ensure LiteLLM gets a provider-prefixed model id."""
    value = model_id.strip()
    if not value:
        return value
    if "/" in value:
        return value
    # Backward compatible with COACH_MODEL=claude-sonnet-5-5
    return f"{default_provider}/{value}"


def _key_for_model(settings: Settings, model_id: str) -> str:
    provider = model_id.split("/", 1)[0].lower()
    mapping = {
        "anthropic": settings.anthropic_api_key,
        "openai": settings.openai_api_key,
        "azure": settings.azure_api_key,
        "gemini": settings.gemini_api_key,
        "google": settings.gemini_api_key,
    }
    return (mapping.get(provider) or "").strip()


def parse_fallback_models(raw: str) -> list[str]:
    return [normalize_model_id(part) for part in raw.split(",") if part.strip()]


def build_routed_models(settings: Settings | None = None) -> list[RoutedModel]:
    settings = settings or get_settings()
    primary_id = normalize_model_id(settings.coach_primary_model or settings.coach_model)
    models: list[RoutedModel] = []

    primary_key = _key_for_model(settings, primary_id)
    if primary_id and primary_key:
        models.append(RoutedModel(PRIMARY_GROUP, primary_id, primary_key))

    for index, model_id in enumerate(parse_fallback_models(settings.coach_fallback_models)):
        key = _key_for_model(settings, model_id)
        if not key:
            logger.warning(
                "Skipping fallback model without API key configured",
                extra={"model": model_id},
            )
            continue
        models.append(
            RoutedModel(f"{FALLBACK_GROUP_PREFIX}-{index}", model_id, key)
        )

    return models


def has_litellm_credentials(settings: Settings | None = None) -> bool:
    return any(build_routed_models(settings))


@lru_cache
def get_litellm_router():
    """Cached Router instance so cooldowns persist across requests in-process."""
    from litellm import Router

    settings = get_settings()
    routed = build_routed_models(settings)
    if not routed:
        raise RuntimeError("No LiteLLM models with API keys configured")

    model_list = []
    for item in routed:
        model_list.append(
            {
                "model_name": item.group,
                "litellm_params": {
                    "model": item.model_id,
                    "api_key": item.api_key,
                    "timeout": settings.coach_timeout_seconds,
                },
            }
        )

    fallback_groups = [m.group for m in routed[1:]]
    fallbacks = [{PRIMARY_GROUP: fallback_groups}] if fallback_groups else []

    return Router(
        model_list=model_list,
        fallbacks=fallbacks,
        num_retries=settings.coach_num_retries,
        timeout=settings.coach_timeout_seconds,
        cooldown_time=settings.coach_cooldown_seconds,
        allowed_fails=settings.coach_allowed_fails,
        routing_strategy="simple-shuffle",
    )


def reset_litellm_router_cache() -> None:
    """Test helper to rebuild the router after settings changes."""
    get_litellm_router.cache_clear()
