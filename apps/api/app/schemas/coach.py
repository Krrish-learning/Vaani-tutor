"""Coach JSON contract — validated strictly before it reaches the UI."""

from typing import Literal

from pydantic import BaseModel, Field, field_validator

ALLOWED_PATTERNS = {
    "missing_articles",
    "rambling",
    "filler_words",
    "tense_mixing",
    "hinglish_phrasing",
    "weak_openings",
    "no_structure",
    "hedging_too_much",
    "wrong_prepositions",
    "overlong_sentences",
}

PatternTag = Literal[
    "missing_articles",
    "rambling",
    "filler_words",
    "tense_mixing",
    "hinglish_phrasing",
    "weak_openings",
    "no_structure",
    "hedging_too_much",
    "wrong_prepositions",
    "overlong_sentences",
]


class Scores(BaseModel):
    clarity: int = Field(ge=0, le=100)
    structure: int = Field(ge=0, le=100)
    brevity: int = Field(ge=0, le=100)
    confidence: int = Field(ge=0, le=100)


class CoachFeedback(BaseModel):
    reply: str = Field(min_length=1, max_length=600)
    top_fix: str = Field(min_length=1, max_length=400)
    better: str = Field(min_length=1, max_length=1200)
    scores: Scores
    fillers: list[str] = Field(default_factory=list, max_length=20)
    patterns: list[str] = Field(default_factory=list, max_length=2)

    @field_validator("patterns")
    @classmethod
    def validate_patterns(cls, value: list[str]) -> list[str]:
        cleaned: list[str] = []
        for tag in value[:2]:
            if tag in ALLOWED_PATTERNS and tag not in cleaned:
                cleaned.append(tag)
        return cleaned

    @field_validator("fillers")
    @classmethod
    def normalize_fillers(cls, value: list[str]) -> list[str]:
        return [f.strip().lower() for f in value if f and f.strip()][:20]
