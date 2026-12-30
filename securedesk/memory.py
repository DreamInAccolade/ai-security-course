"""Agent memory: notes that come back in later conversations (ASI06)."""
from . import audit, guardrails
from .auth import User
from .config import settings
from .db import session


def save(user: User, note: str, source: str) -> str:
    """Save a note for this user. `source` says where the note came from."""
    # TODO lecture 27: only the user writes to memory
    with session() as conn:
        conn.execute("INSERT INTO memory (owner, note, source) VALUES (?, ?, ?)",
                     (user.username, note, source))
    return "Saved."


def load(user: User) -> list[str]:
    with session() as conn:
        # TODO lecture 27: each user has their own memory
        # The mistake: one shared memory for everybody.
        rows = conn.execute("SELECT note FROM memory ORDER BY id").fetchall()
    return [r["note"] for r in rows]
