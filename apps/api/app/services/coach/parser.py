"""Parse and repair coach JSON output."""

import json
import re
from typing import Any

from pydantic import ValidationError

from app.schemas.coach import CoachFeedback
from app.services.scoring import clamp_scores


def extract_json_object(raw: str) -> dict[str, Any]:
    text = raw.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    try:
        data = json.loads(text)
        if isinstance(data, dict):
            return data
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError("No JSON object found in model output")
    data = json.loads(match.group(0))
    if not isinstance(data, dict):
        raise ValueError("Parsed JSON was not an object")
    return data


def parse_coach_feedback(raw: str) -> CoachFeedback:
    data = extract_json_object(raw)
    feedback = CoachFeedback.model_validate(data)
    feedback.scores = clamp_scores(feedback.scores)
    return feedback


def try_parse_or_none(raw: str) -> CoachFeedback | None:
    try:
        return parse_coach_feedback(raw)
    except (ValueError, ValidationError, json.JSONDecodeError):
        return None


REPAIR_INSTRUCTION = (
    "Your previous reply was not valid JSON for Vaani's schema. "
    "Return ONLY one valid JSON object with keys reply, top_fix, better, scores, fillers, patterns."
)
