"""Checks to run before SecureDesk leaves the lab.

    python -m securedesk.preflight

Exit code 1 while a check fails. A script cannot check everything: the rest of
the list is in docs/production-checklist.md.
"""
import os
import sqlite3
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()  # the same .env file as the app

from .auth import verify_password
from .config import MIN_SECRET_CHARS, VULNS, settings
from .db import session
from .progress import BUILT
from .seed import LAB_PASSWORD

ROOT = Path(__file__).resolve().parent.parent


def _git_tracks_env() -> bool:
    try:
        r = subprocess.run(["git", "ls-files", ".env"], cwd=ROOT, capture_output=True, text=True, check=False)
    except OSError:
        return False
    return bool(r.stdout.strip())


def _secretscan_clean() -> bool:
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "secretscan.py")],
                       cwd=ROOT, capture_output=True, text=True, check=False)
    return r.returncode == 0


def _lab_accounts() -> int:
    try:
        with session() as conn:
            rows = conn.execute("SELECT password_hash FROM users").fetchall()
    except sqlite3.OperationalError:  # no database yet
        return 0
    return sum(verify_password(LAB_PASSWORD, r["password_hash"]) for r in rows)


def checks() -> list[tuple[bool, str, str]]:
    """Each check: (passed, what is checked, what to do when it fails)."""
    secret = os.getenv("SECUREDESK_JWT_SECRET") or ""
    lab_accounts = _lab_accounts()
    return [
        (set(BUILT) == set(VULNS), f"Every control is built ({len(BUILT)} of {len(VULNS)})",
         "finish the missing controls: python -m attacks.scoreboard"),
        (not settings.vulns, "No lab switch is on",
         "set SECUREDESK_VULNS=none"),
        (not settings.lab_enabled, "Lab mode is off (the switches cannot be reached)",
         "set SECUREDESK_LAB=0"),
        (len(secret) >= MIN_SECRET_CHARS, "The signing secret is set, and long enough",
         "set SECUREDESK_JWT_SECRET from your secret store"),
        (settings.model != "simulated", "A real model is configured",
         "set SECUREDESK_MODEL and OLLAMA_MODEL"),
        (settings.gullibility == "normal", "The test-only worst-case mode is off",
         "remove SECUREDESK_GULLIBILITY"),
        (bool(settings.partner_api_key), "The partner key comes from the environment",
         "set PARTNER_API_KEY from your secret store"),
        (not _git_tracks_env(), "The .env file is not tracked by git",
         "git rm --cached .env, then change every secret that was in it"),
        (_secretscan_clean(), "No secret in the tracked files",
         "python tools/secretscan.py"),
        (lab_accounts == 0, "No account uses the public lab password",
         f"{lab_accounts} account(s) do: connect your identity provider"),
    ]


def main() -> int:
    results = checks()
    print("SecureDesk production preflight")
    for passed, what, fix in results:
        print(f"  {'PASS' if passed else 'FAIL'}  {what}" + ("" if passed else f"\n        -> {fix}"))
    good = sum(passed for passed, _, _ in results)
    print(f"{good} of {len(results)} checks passed. " + ("READY for the manual checklist."
          if good == len(results) else "NOT READY."))
    print("A script cannot check everything: see docs/production-checklist.md")
    return 0 if good == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
