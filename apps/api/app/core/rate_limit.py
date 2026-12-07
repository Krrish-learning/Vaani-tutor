"""Simple in-memory per-user rate limiter for turns."""

from collections import defaultdict, deque
from time import time

from app.core.config import get_settings
from app.core.errors import api_error


class TurnRateLimiter:
    def __init__(self) -> None:
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def check(self, user_id: str) -> None:
        settings = get_settings()
        limit = settings.turns_rate_limit_per_minute
        window = 60.0
        now = time()
        bucket = self._hits[user_id]
        while bucket and now - bucket[0] > window:
            bucket.popleft()
        if len(bucket) >= limit:
            raise api_error(
                "rate_limited",
                f"Too many answers in a short time. Wait a minute (limit {limit}/min).",
                status_code=429,
            )
        bucket.append(now)


turn_rate_limiter = TurnRateLimiter()
