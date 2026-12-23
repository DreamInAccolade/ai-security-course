"""Turn the audit trail into a few numbers and a few alerts.

    python -m securedesk.monitor                  # the last 60 minutes
    python -m securedesk.monitor --minutes 1440   # the last day

Exit code 1 when at least one alert fires, so a scheduler can notify someone.
"""
import json
from collections import Counter
from datetime import datetime

from dotenv import load_dotenv

load_dotenv()  # the same .env file as the app, so both read the same database

from .db import session

# event, how many times by the same person inside the window, what it means
RULES = [
    ("injection_signal", 3, "repeated injection signals"),
    ("tool_denied", 3, "repeated refused tool calls"),
    ("rate_limited", 5, "keeps hitting the rate limit"),
    ("output_link_removed", 1, "an answer tried to send data to another site"),
    ("step_limit", 1, "an agent loop was stopped"),
    ("budget_exhausted", 1, "the daily budget is spent"),
]
FAST_APPROVAL_SECONDS = 5


def events(minutes: int = 60) -> list[dict]:
    with session() as conn:
        rows = conn.execute("SELECT * FROM audit WHERE ts >= datetime('now', ?) ORDER BY id",
                            (f"-{minutes} minutes",)).fetchall()
    return [dict(r) for r in rows]


def summary(rows: list[dict]) -> Counter:
    return Counter(r["event"] for r in rows)


def alerts(rows: list[dict]) -> list[str]:
    found: list[str] = []
    # --- lecture 34: alert rules ---
    per_actor = Counter((r["event"], r["actor"]) for r in rows)
    for event, limit, meaning in RULES:
        for (name, actor), count in sorted(per_actor.items()):
            if name == event and count >= limit:
                found.append(f"{actor}: {meaning} ({event} x{count})")
    # An approval given seconds after the request was probably not read.
    asked = {json.loads(r["detail"])["id"]: r["ts"] for r in rows
             if r["event"] == "approval_requested"}
    for r in rows:
        if r["event"] == "approval_approved":
            request_id = json.loads(r["detail"])["id"]
            if request_id in asked:
                waited = (datetime.fromisoformat(r["ts"])
                          - datetime.fromisoformat(asked[request_id])).total_seconds()
                if waited < FAST_APPROVAL_SECONDS:
                    found.append(f"{r['actor']}: approved request {request_id} "
                                 f"{waited:.0f} seconds after it was made")
    # --- end lecture 34 ---
    return found


def report(minutes: int = 60) -> tuple[str, int]:
    rows = events(minutes)
    lines = [f"SecureDesk security events, last {minutes} minutes: {len(rows)}"]
    lines += [f"  {event:<24}{count:>5}" for event, count in sorted(summary(rows).items())]
    found = alerts(rows)
    lines.append(f"Alerts: {len(found)}")
    lines += [f"  ALERT  {text}" for text in found]
    return "\n".join(lines), len(found)


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Summary and alerts from the audit trail.")
    parser.add_argument("--minutes", type=int, default=60, help="size of the window (default 60)")
    text, count = report(parser.parse_args().minutes)
    print(text)
    return 1 if count else 0


if __name__ == "__main__":
    raise SystemExit(main())
