import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

import pytest
from session_engine.stability_score import compute_stability_score
from session_engine.tests.test_data import CASES

TOLERANCE = 0.05


@pytest.mark.parametrize("name,session,expected", CASES)
def test_cases(name, session, expected):
    result = compute_stability_score(session)["session_stability_score"]
    assert abs(result - expected) <= TOLERANCE, f"[{name}] expected ≈{expected}, got {result}"


def test_score_clamped_to_one():
    score = compute_stability_score({"recent_queries": ["check balance"] * 10})["session_stability_score"]
    assert score <= 1.0

def test_score_clamped_to_zero():
    score = compute_stability_score({"recent_queries": ["card limit", "loan apply", "insurance claim", "savings account", "card limit"]})["session_stability_score"]
    assert score >= 0.0

def test_output_key_present():
    assert "session_stability_score" in compute_stability_score({"recent_queries": ["test query"]})

def test_missing_queries_key():
    assert compute_stability_score({})["session_stability_score"] == 0.0
