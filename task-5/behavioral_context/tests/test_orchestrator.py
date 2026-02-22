import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

import pytest
from behavioral_context.behavioral_orchestrator import orchestrate

def test_orchestrator_full_contract():
    raw = {
        "user_id": "U12345",
        "active_product": "loan",
        "risk_profile": "low",
        "time_of_day": "14:00",
        "geo_pattern": {"usual_country": "IN", "current_country": "IN"},
        "recent_queries": ["check loan status", "loan interest rates"]
    }
    
    result = orchestrate(raw)
    
    # Verify contract keys
    assert "context_boost_map" in result
    assert "risk_modifier" in result
    assert "session_stability_score" in result
    assert "anomaly_flag" in result
    assert "explanation" in result
    
    # Verify values
    assert result["risk_modifier"] == 1.0
    assert result["anomaly_flag"] is False
    assert result["session_stability_score"] > 0.5
    assert result["context_boost_map"]["product:loan"] > 1.0


def test_orchestrator_risky_anomaly():
    raw = {
        "risk_profile": "high",
        "geo_pattern": {"usual_country": "IN", "current_country": "US"} # Geo mismatch
    }
    
    result = orchestrate(raw)
    
    assert result["risk_modifier"] > 1.0
    assert result["anomaly_flag"] is True
    assert "geographical location mismatch" in result["explanation"]["risk_reason"]


def test_orchestrator_stability_switch():
    raw = {
        "recent_queries": [
            "credit card apply",
            "car loan rates" # Topic switch
        ]
    }
    
    result = orchestrate(raw)
    
    assert result["session_stability_score"] < 0.5
    assert "frequent switching" in result["explanation"]["stability_reason"]


def test_orchestrator_performance():
    import time
    raw = {
        "user_id": "U12345",
        "active_product": "card",
        "recent_queries": ["q1", "q2", "q3", "q4", "q5"]
    }
    
    start = time.perf_counter()
    for _ in range(100):
        orchestrate(raw)
    avg_ms = ((time.perf_counter() - start) / 100) * 1000
    
    # Acceptance criteria: < 5ms
    assert avg_ms < 5.0
    import logging
    logging.basicConfig(level=logging.INFO)
    logging.info(f"Average execution time: {avg_ms:.4f}ms")


def test_orchestrator_empty_input_safety():
    # Should not crash on empty dict
    result = orchestrate({})
    assert result["risk_modifier"] == 1.0
    assert result["session_stability_score"] == 0.0
    assert result["anomaly_flag"] is False
    assert "minimal risk" in result["explanation"]["risk_reason"]
