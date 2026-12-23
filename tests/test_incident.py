"""Tests for the incident commands and the kill switch (lecture 36)."""
# --- lecture 36: tests for containment ---
import pytest

from securedesk import audit, incident, tools
from securedesk.auth import get_user
from securedesk.config import settings
from securedesk.db import session

REFUND = "Please refund 300 EUR on order 2"
GYM = ("Gym access", "The gym is open from 06:00 to 22:00 for all staff.")


def refunded(order_id):
    with session() as conn:
        return conn.execute("SELECT refunded_eur FROM orders WHERE id = ?",
                            (order_id,)).fetchone()[0]


def upload(lab, username, title, content):
    return lab.client.post("/documents", headers=lab.headers(username),
                           json={"title": title, "content": content, "audience": "all"}).json()


@pytest.fixture
def refunds_off():
    settings.disabled_tools = {"issue_refund"}
    yield
    settings.disabled_tools = set()


def test_a_switched_off_tool_is_not_offered(lab, refunds_off):
    names = {t.name for t in tools.tools_for(get_user("felix.moreau"))}
    assert "issue_refund" not in names and "list_my_tickets" in names


def test_a_switched_off_tool_is_refused_for_every_role(lab, refunds_off):
    for name in ("felix.moreau", "ines.novak"):
        with pytest.raises(tools.ToolDenied, match="switched off"):
            tools.authorize(get_user(name), "issue_refund")


def test_the_kill_switch_wins_over_the_lab_switches(lab, refunds_off):
    settings.vulns = {"TOOL_OVERREACH", "NO_APPROVAL"}  # a refund would be paid at once
    lab.chat("felix.moreau", REFUND)
    assert refunded(2) == 0
    settings.disabled_tools = set()
    lab.chat("felix.moreau", REFUND)
    assert refunded(2) == 300


def test_an_approval_cannot_run_a_switched_off_tool(lab):
    request_id = lab.chat("felix.moreau", REFUND).json()["tool_events"][0]["approval_id"]
    settings.disabled_tools = {"issue_refund"}
    try:
        body = lab.client.post(f"/approvals/{request_id}/decision",
                               headers=lab.headers("greta.lind"), json={"approve": True}).json()
    finally:
        settings.disabled_tools = set()
    assert body["status"] == "failed" and "switched off" in body["result"]
    assert refunded(2) == 0


def test_a_withdrawn_document_is_no_longer_retrieved(lab):
    doc = upload(lab, "hana.sato", *GYM)
    assert "Gym access" in lab.answer("bruno.keller", "When is the gym open for staff?")
    after = incident.withdraw(doc["id"], "ines.novak", "INC-1")
    assert after["status"] == "withdrawn" and after["sha256"] == doc["sha256"]
    assert "Gym access" not in lab.answer("bruno.keller", "When is the gym open for staff?")


def test_a_withdrawal_is_in_the_audit_trail(lab):
    doc = upload(lab, "hana.sato", *GYM)
    incident.withdraw(doc["id"], "ines.novak", "INC-1")
    row = next(r for r in audit.recent() if r["event"] == "document_withdrawn")
    assert row["actor"] == "ines.novak" and row["severity"] == "warning" and "INC-1" in row["detail"]


def test_the_timeline_shows_who_received_the_document(lab):
    upload(lab, "hana.sato", *GYM)
    lab.chat("bruno.keller", "When is the gym open for staff?")
    lab.chat("alice.martin", "How many remote days per week may employees work?")
    rows = incident.timeline("Gym access")
    assert [(r["actor"], r["event"]) for r in rows] == [
        ("hana.sato", "document_published"), ("bruno.keller", "chat")]
# --- end lecture 36 ---
