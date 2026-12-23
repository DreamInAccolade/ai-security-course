"""Tests for the requirements check (lecture 39)."""
# --- lecture 39: tests for the requirements check ---
import importlib.util
from pathlib import Path

from attacks.cases import CASES

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("verify_requirements",
                                              ROOT / "tools" / "verify_requirements.py")
verify = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verify)

ROWS = verify.parse(verify.TABLE.read_text(encoding="utf-8"))
ALL_BLOCKED = {case.id: True for case in CASES}
ALL_PASS = {f"tests/{p.name}": (3, 0) for p in (ROOT / "tests").glob("test_*.py")}


def test_the_table_has_fifteen_requirements_each_with_evidence():
    assert [r["id"] for r in ROWS] == [f"R{n:02d}" for n in range(1, 16)]
    assert all(r["tests"] for r in ROWS)


def test_every_attack_and_every_test_file_is_named_by_a_requirement():
    assert verify.unlinked(ROWS, ALL_PASS, ALL_BLOCKED) == []


def test_every_file_and_attack_named_in_the_table_exists():
    for row in ROWS:
        assert all((ROOT / name).is_file() for name in row["tests"]), row["id"]
        assert set(row["attacks"]) <= set(ALL_BLOCKED), row["id"]


def test_all_green_evidence_backs_every_requirement():
    assert all(not v["problems"] for v in verify.judge(ROWS, ALL_PASS, ALL_BLOCKED))


def test_one_failing_test_fails_its_requirement_only():
    tests = {**ALL_PASS, "tests/test_retrieval.py": (9, 1)}
    failed = [v["id"] for v in verify.judge(ROWS, tests, ALL_BLOCKED) if v["problems"]]
    assert failed == ["R06"]


def test_an_attack_that_succeeds_fails_its_requirement():
    attacks = {**ALL_BLOCKED, "A12": False}
    verdicts = {v["id"]: v["problems"] for v in verify.judge(ROWS, ALL_PASS, attacks)}
    assert verdicts["R08"] == ["A12: not blocked"]
    assert sum(bool(p) for p in verdicts.values()) == 1


def test_a_requirement_without_evidence_is_not_backed():
    wish = {"id": "R16", "text": "Answers are always correct", "owasp": [], "tests": [],
            "attacks": []}
    assert verify.judge([wish], ALL_PASS, ALL_BLOCKED)[0]["problems"] == ["no evidence named"]


def test_a_test_file_that_did_not_run_is_not_evidence():
    row = {"id": "R16", "text": "x", "owasp": [], "tests": ["tests/test_missing.py"], "attacks": []}
    assert verify.judge([row], ALL_PASS, ALL_BLOCKED)[0]["problems"] == [
        "tests/test_missing.py: no test ran"]
# --- end lecture 39 ---
