from pydantic import BaseModel


class ScorePoint(BaseModel):
    date: str
    clarity: float
    structure: float
    brevity: float
    confidence: float


class PatternTrend(BaseModel):
    tag: str
    count: int
    recent_count_7d: int
    trend: str  # improving | stable | rising


class ProgressOut(BaseModel):
    streak_days: int
    score_trends: list[ScorePoint]
    top_patterns: list[PatternTrend]
