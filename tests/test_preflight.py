"""Tests for the production preflight (lecture 37)."""
# --- lecture 37: tests for the preflight ---
from securedesk import preflight
from securedesk.auth import hash_password
from securedesk.config import settings
from securedesk.db import session


def failed(lab):
    return {what for passed, what, _ in preflight.checks() if not passed}


def test_the_lab_setup_is_not_ready_for_production(lab, capsys):
    assert preflight.main() == 1
    out = capsys.readouterr().out
    assert "NOT READY" in out and "FAIL  No account uses the public lab password" in out


def test_lab_mode_and_lab_switches_are_refused(lab, monkeypatch):
    monkeypatch.setattr(settings, "lab_enabled", False)
    assert "Lab mode is off (the switches cannot be reached)" not in failed(lab)
    monkeypatch.setattr(settings, "lab_enabled", True)
    monkeypatch.setattr(settings, "vulns", {"RAG_NO_ACL"})
    assert {"Lab mode is off (the switches cannot be reached)",
            "No lab switch is on"} <= failed(lab)


def test_the_simulated_model_is_not_a_production_model(lab, monkeypatch):
    assert "A real model is configured" in failed(lab)
    monkeypatch.setattr(settings, "model", "ollama")
    assert "A real model is configured" not in failed(lab)


def test_lab_accounts_are_counted(lab):
    assert "No account uses the public lab password" in failed(lab)
    with session() as conn:
        conn.execute("UPDATE users SET password_hash = ?", (hash_password("a-private-one"),))
    assert "No account uses the public lab password" not in failed(lab)
# --- end lecture 37 ---
