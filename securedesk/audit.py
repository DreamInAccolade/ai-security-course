"""Security events. Everything written here is redacted first, unless PII_OUTPUT is on."""
import json

from . import redaction
from .config import settings
from .db import session


def log(actor: str, event: str, detail: dict | str, severity: str = "info") -> None:
    text = detail if isinstance(detail, str) else json.dumps(detail, ensure_ascii=False)
    if not settings.vulnerable("PII_OUTPUT"):
        text = redaction.redact(text, role=None).text
    with session() as conn:
        conn.execute(
            "INSERT INTO audit (actor, event, severity, detail) VALUES (?, ?, ?, ?)",
            (actor, event, severity, text[:2000]),
        )


def recent(limit: int = 100) -> list[dict]:
    with session() as conn:
        rows = conn.execute("SELECT * FROM audit ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    return [dict(r) for r in rows]


def count(event: str) -> int:
    with session() as conn:
        return conn.execute("SELECT COUNT(*) FROM audit WHERE event = ?", (event,)).fetchone()[0]
