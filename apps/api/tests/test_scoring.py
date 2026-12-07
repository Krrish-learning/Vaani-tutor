from app.schemas.coach import Scores
from app.services.scoring import clamp_score, clamp_scores, detect_fillers


def test_clamp_score() -> None:
    assert clamp_score(-10) == 0
    assert clamp_score(150) == 100
    assert clamp_score(72.4) == 72


def test_clamp_scores() -> None:
    scores = clamp_scores(
        {"clarity": -1, "structure": 200, "brevity": 50, "confidence": 101}
    )
    assert scores.clarity == 0
    assert scores.structure == 100
    assert scores.brevity == 50
    assert scores.confidence == 100
    # Also works when Scores is already valid.
    assert clamp_scores(Scores(clarity=10, structure=20, brevity=30, confidence=40)).clarity == 10


def test_detect_fillers() -> None:
    found = detect_fillers("Um I was like basically ready you know")
    assert "um" in found
    assert "like" in found
