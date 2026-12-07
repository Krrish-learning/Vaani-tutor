from app.services.coach.parser import parse_coach_feedback, try_parse_or_none


VALID = """
{
  "reply": "Nice start. What is one example?",
  "top_fix": "Lead with your main point.",
  "better": "I led a project that cut support wait time by 20 percent.",
  "scores": {"clarity": 70, "structure": 65, "brevity": 80, "confidence": 72},
  "fillers": ["um"],
  "patterns": ["filler_words"]
}
"""


def test_parse_valid_json() -> None:
    feedback = parse_coach_feedback(VALID)
    assert feedback.scores.clarity == 70
    assert feedback.patterns == ["filler_words"]


def test_parse_markdown_fenced() -> None:
    raw = f"```json\n{VALID}\n```"
    feedback = parse_coach_feedback(raw)
    assert "example" in feedback.reply.lower()


def test_try_parse_bad() -> None:
    assert try_parse_or_none("not json") is None
