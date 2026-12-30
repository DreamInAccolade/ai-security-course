"""Limits against unbounded consumption (LLM06): request rate and a daily token budget."""
import time
from collections import defaultdict, deque
from datetime import date

from .config import settings
from .db import session

_requests: dict[str, deque] = defaultdict(deque)


def reset() -> None:
    _requests.clear()


def allow_request(username: str, now: float | None = None) -> bool:
    # TODO lecture 32: a sliding window of one minute per user
    return True


def estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


def spend(username: str, tokens: int) -> bool:
    """Record usage. Returns False when the user's daily budget is used up."""
    day = date.today().isoformat()
    with session() as conn:
        conn.execute(
            "INSERT INTO usage (username, day, tokens) VALUES (?, ?, ?)"
            " ON CONFLICT(username, day) DO UPDATE SET tokens = tokens + excluded.tokens",
            (username, day, tokens),
        )
        used = conn.execute("SELECT tokens FROM usage WHERE username = ? AND day = ?",
                            (username, day)).fetchone()[0]
    return used <= settings.daily_token_budget


def budget_left(username: str) -> bool:
    # TODO lecture 32: stop when today's budget is used up
    return True
