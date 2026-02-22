import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

import pytest
from behavioral_context.feature_extractor import extract, UserFeatures


# ── Output type ───────────────────────────────────────────────────────────────
def test_returns_user_features_instance():
    result = extract({})
    assert isinstance(result, UserFeatures)


# ── Missing fields — safe defaults ────────────────────────────────────────────
def test_empty_input_safe_defaults():
    f = extract({})
    assert f.product_keywords    == []
    assert f.query_tokens        == []
    assert f.product_switch_count == 0
    assert f.is_late_night       is False
    assert f.geo_mismatch        is False
    assert f.auth_failure_count  == 0
    assert f.risk_profile        == "low"
    assert f.user_id             == ""
    assert f.raw_query_count     == 0


def test_missing_recent_queries_defaults_to_empty():
    f = extract({"risk_profile": "high"})
    assert f.product_keywords == []
    assert f.raw_query_count  == 0


def test_missing_time_of_day_not_late_night():
    f = extract({})
    assert f.is_late_night is False


def test_missing_geo_pattern_no_mismatch():
    f = extract({})
    assert f.geo_mismatch is False


def test_missing_auth_attempts_defaults_zero():
    f = extract({})
    assert f.auth_failure_count == 0


def test_missing_user_id_defaults_empty_string():
    f = extract({})
    assert f.user_id == ""


# ── Product keyword extraction ────────────────────────────────────────────────
def test_product_keywords_extracted_from_queries():
    f = extract({"recent_queries": ["check credit card balance", "increase limit"]})
    assert "card" in f.product_keywords or "credit" in f.product_keywords
    assert "balance" in f.product_keywords or "limit" in f.product_keywords


def test_no_product_keywords_in_generic_query():
    f = extract({"recent_queries": ["hello there", "how are you"]})
    assert f.product_keywords == []


# ── Query tokens ──────────────────────────────────────────────────────────────
def test_query_tokens_length_matches_query_count():
    queries = ["check balance", "apply loan"]
    f = extract({"recent_queries": queries})
    assert len(f.query_tokens) == 2


def test_query_tokens_are_sets_of_strings():
    f = extract({"recent_queries": ["check balance"]})
    assert isinstance(f.query_tokens[0], set)
    assert all(isinstance(t, str) for t in f.query_tokens[0])


def test_stop_words_removed_from_tokens():
    f = extract({"recent_queries": ["check my balance"]})
    # "my" is a stop word
    assert "my" not in f.query_tokens[0]


# ── Product switch count ──────────────────────────────────────────────────────
def test_product_switch_detected():
    f = extract({"recent_queries": ["check card balance", "apply for loan"]})
    assert f.product_switch_count >= 1


def test_no_switch_same_product():
    f = extract({"recent_queries": ["card balance", "card limit", "credit card"]})
    assert f.product_switch_count == 0


def test_no_switch_with_single_query():
    f = extract({"recent_queries": ["check balance"]})
    assert f.product_switch_count == 0


# ── Late night detection ──────────────────────────────────────────────────────
def test_is_late_night_at_02_30():
    f = extract({"time_of_day": "02:30"})
    assert f.is_late_night is True


def test_is_late_night_at_01_00():
    f = extract({"time_of_day": "01:00"})
    assert f.is_late_night is True


def test_not_late_night_at_04_00():
    f = extract({"time_of_day": "04:00"})
    assert f.is_late_night is False


def test_not_late_night_at_midday():
    f = extract({"time_of_day": "12:00"})
    assert f.is_late_night is False


def test_bad_time_format_does_not_crash():
    f = extract({"time_of_day": "not-a-time"})
    assert f.is_late_night is False


# ── Geo mismatch ──────────────────────────────────────────────────────────────
def test_geo_mismatch_different_countries():
    f = extract({"geo_pattern": {"usual_country": "IN", "current_country": "US"}})
    assert f.geo_mismatch is True


def test_no_geo_mismatch_same_country():
    f = extract({"geo_pattern": {"usual_country": "IN", "current_country": "IN"}})
    assert f.geo_mismatch is False


def test_geo_mismatch_case_insensitive():
    f = extract({"geo_pattern": {"usual_country": "in", "current_country": "IN"}})
    assert f.geo_mismatch is False


def test_invalid_geo_type_no_crash():
    f = extract({"geo_pattern": "not-a-dict"})
    assert f.geo_mismatch is False


# ── Auth failure count ────────────────────────────────────────────────────────
def test_auth_failure_count_extracted():
    f = extract({"failed_auth_attempts_last_24h": 4})
    assert f.auth_failure_count == 4


def test_auth_failure_non_int_defaults_zero():
    f = extract({"failed_auth_attempts_last_24h": "many"})
    assert f.auth_failure_count == 0


# ── Risk profile normalisation ────────────────────────────────────────────────
def test_risk_profile_high():
    f = extract({"risk_profile": "high"})
    assert f.risk_profile == "high"


def test_risk_profile_case_normalised():
    f = extract({"risk_profile": "HIGH"})
    assert f.risk_profile == "high"


def test_risk_profile_unknown_defaults_low():
    f = extract({"risk_profile": "extreme"})
    assert f.risk_profile == "low"


def test_risk_profile_none_defaults_low():
    f = extract({"risk_profile": None})
    assert f.risk_profile == "low"


# ── Invalid input type ────────────────────────────────────────────────────────
def test_invalid_input_type_raises_type_error():
    with pytest.raises(TypeError):
        extract("not a dict")

def test_invalid_input_list_raises_type_error():
    with pytest.raises(TypeError):
        extract(["query1", "query2"])


# ── Full integration input ────────────────────────────────────────────────────
def test_full_input_extraction():
    raw = {
        "user_id": "U12345",
        "recent_queries": ["check balance", "increase credit limit"],
        "risk_profile": "medium",
        "time_of_day": "02:30",
        "geo_pattern": {"usual_country": "IN", "current_country": "US"},
        "failed_auth_attempts_last_24h": 2,
    }
    f = extract(raw)
    assert f.user_id             == "U12345"
    assert f.risk_profile        == "medium"
    assert f.is_late_night       is True
    assert f.geo_mismatch        is True
    assert f.auth_failure_count  == 2
    assert f.raw_query_count     == 2
    assert len(f.query_tokens)   == 2
