import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

import pytest
from risk_engine.risk_rules import compute_risk
from risk_engine.tests.test_data import CASES

TOLERANCE = 0.01


# ── Parametrised cases ─────────────────────────────────────────────────────────
@pytest.mark.parametrize("name,session,expected", CASES)
def test_risk_cases(name, session, expected):
    result = compute_risk(session)
    assert abs(result["risk_modifier"] - expected["risk_modifier"]) <= TOLERANCE, (
        f"[{name}] modifier: expected {expected['risk_modifier']}, got {result['risk_modifier']}"
    )
    assert result["anomaly_flag"] == expected["anomaly_flag"], (
        f"[{name}] anomaly_flag: expected {expected['anomaly_flag']}, got {result['anomaly_flag']}"
    )
    assert set(result["reasons"]) == set(expected["reasons"]), (
        f"[{name}] reasons: expected {expected['reasons']}, got {result['reasons']}"
    )


# ── Cap test ───────────────────────────────────────────────────────────────────
def test_modifier_never_exceeds_cap():
    """Score must always be capped at 1.5 no matter the inputs."""
    session = {
        "risk_profile": "high",
        "failed_auth_attempts_last_24h": 10,
        "device_change_flag": True,
        "geo_pattern": {"usual_country": "IN", "current_country": "US"},
        "time_of_day": "02:00",
    }
    result = compute_risk(session)
    assert result["risk_modifier"] <= 1.5


# ── Floor test ─────────────────────────────────────────────────────────────────
def test_modifier_floor_is_base():
    """Score never drops below 1.0 for a clean session."""
    result = compute_risk({})
    assert result["risk_modifier"] >= 1.0


# ── Output keys ────────────────────────────────────────────────────────────────
def test_output_has_all_keys():
    result = compute_risk({})
    assert "risk_modifier" in result
    assert "anomaly_flag" in result
    assert "reasons" in result


# ── Anomaly flag: geo mismatch alone ──────────────────────────────────────────
def test_anomaly_flag_on_geo_mismatch():
    session = {
        "geo_pattern": {"usual_country": "IN", "current_country": "US"}
    }
    assert compute_risk(session)["anomaly_flag"] is True


# ── Anomaly flag: failed attempts ──────────────────────────────────────────────
def test_anomaly_flag_on_failed_attempts():
    assert compute_risk({"failed_auth_attempts_last_24h": 3})["anomaly_flag"] is True


# ── Anomaly flag: device change + high risk ────────────────────────────────────
def test_anomaly_flag_device_change_high_risk():
    session = {"risk_profile": "high", "device_change_flag": True}
    assert compute_risk(session)["anomaly_flag"] is True


# ── No anomaly for safe session ────────────────────────────────────────────────
def test_no_anomaly_clean_session():
    session = {
        "risk_profile": "low",
        "failed_auth_attempts_last_24h": 0,
        "device_change_flag": False,
        "geo_pattern": {"usual_country": "IN", "current_country": "IN"},
        "time_of_day": "11:00",
    }
    assert compute_risk(session)["anomaly_flag"] is False


# ── Late night boundary ────────────────────────────────────────────────────────
def test_late_night_boundary_01_00():
    result = compute_risk({"time_of_day": "01:00"})
    assert "late_night_activity" in result["reasons"]

def test_not_late_night_at_04_00():
    result = compute_risk({"time_of_day": "04:00"})
    assert "late_night_activity" not in result["reasons"]


# ── Invalid input type ─────────────────────────────────────────────────────────
def test_invalid_input_type():
    with pytest.raises(TypeError):
        compute_risk("not a dict")
