"""Score helpers used by the mock coach and tests."""

from typing import Mapping

from app.schemas.coach import Scores


def clamp_score(value: int | float) -> int:
    return max(0, min(100, int(round(value))))


def clamp_scores(scores: Scores | Mapping[str, int | float]) -> Scores:
    if isinstance(scores, Scores):
        data = scores.model_dump()
    else:
        data = dict(scores)
    return Scores(
        clarity=clamp_score(data["clarity"]),
        structure=clamp_score(data["structure"]),
        brevity=clamp_score(data["brevity"]),
        confidence=clamp_score(data["confidence"]),
    )


FILLER_WORDS = {
    "um",
    "uh",
    "like",
    "you know",
    "basically",
    "actually",
    "sort of",
    "kind of",
    "i mean",
}


def detect_fillers(text: str) -> list[str]:
    lowered = f" {text.lower()} "
    found: list[str] = []
    for filler in sorted(FILLER_WORDS, key=len, reverse=True):
        needle = f" {filler} "
        if needle in lowered and filler not in found:
            found.append(filler)
    return found
