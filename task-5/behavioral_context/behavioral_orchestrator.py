from typing import Any, Dict
from .feature_extractor import extract, UserFeatures
from .context_boost_engine import compute_boost
from .stability_engine import compute_stability
from .risk_engine import compute_risk

def orchestrate(raw_input: Dict[str, Any]) -> Dict[str, Any]:
    """
    Orchestrate all behavioral engines to produce a unified risk/context score.
    
    Order:
    1. Extract features (normalization)
    2. Compute Context Boost
    3. Compute Session Stability
    4. Compute Risk & Anomaly Flag
    5. Aggregate and Generate Explanations
    
    Performance Target: < 5ms (achievable by avoiding redundant parsing).
    """
    # Step 1: Feature Extraction
    features = extract(raw_input)
    
    # Step 2: Engine Calls
    boost_result     = compute_boost(features)
    stability_result = compute_stability(features)
    risk_result      = compute_risk(features)
    
    # Step 3: Explanation Logic
    # We build human-readable explanations from the rule triggers (reasons) 
    # returned by each engine.
    
    explanation = {
        "risk_reason":      _format_risk_reason(risk_result["reasons"]),
        "boost_reason":     _format_boost_reason(boost_result["reasons"], features.active_product),
        "stability_reason": _format_stability_reason(stability_result["reasons"])
    }
    
    # Step 4: Final Contract Assembly
    return {
        "context_boost_map":       boost_result["boost_map"],
        "risk_modifier":           risk_result["risk_modifier"],
        "session_stability_score": stability_result["stability_score"],
        "anomaly_flag":            risk_result["anomaly_flag"],
        "explanation":             explanation
    }


def _format_risk_reason(reasons: list) -> str:
    if not reasons:
        return "minimal risk detected"
    
    # Map technical tokens to readable strings
    mapping = {
        "high_risk_profile":   "high risk user profile",
        "failed_auth_attempts": "multiple failed authentication attempts",
        "device_change":       "login from new device",
        "geo_mismatch":        "geographical location mismatch",
        "late_night_activity": "activity during late night hours"
    }
    readable = [mapping.get(r, r) for r in reasons]
    return ", ".join(readable)


def _format_boost_reason(reasons: list, active_product: str) -> str:
    if not reasons:
        return "standard context"
    
    parts = []
    # Check for active product boost
    active_matches = [r for r in reasons if r.startswith("active_product")]
    if active_matches:
        parts.append(f"active interest in {active_product}")
        
    # Check for repeated mentions
    repeated = [r.split("_")[-1] for r in reasons if r.startswith("repeated_mentions")]
    if repeated:
        parts.append(f"repeated interest in {', '.join(repeated)}")
        
    return " and ".join(parts) if parts else "general product interest"


def _format_stability_reason(reasons: list) -> str:
    if not reasons:
        return "consistent session"
    
    if "product_topic_switch" in reasons:
        return "frequent switching between products"
    if "repeated_queries" in reasons:
        return "high frequency of identical queries"
    if "consistent_query_overlap" in reasons:
        return "consistent session focus"
        
    return "stable session patterns"


# ── CLI (interactive mode) ────────────────────────────────────────────────────
if __name__ == "__main__":
    import json
    import time
    import logging

    # Configure logging
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
    logger = logging.getLogger(__name__)

    logger.info("=== Behavioral Context Orchestrator ===")

    # Sample input for quick testing
    raw = {
        "user_id": "U12345",
        "active_product": "card",
        "risk_profile": "high",
        "time_of_day": "02:30",
        "geo_pattern": {"usual_country": "IN", "current_country": "US"},
        "failed_auth_attempts_last_24h": 3,
        "recent_queries": [
            "check credit card balance",
            "card limit increase",
            "apply for loan" # Topic switch!
        ]
    }

    start_time = time.perf_counter()
    result = orchestrate(raw)
    end_time = time.perf_counter()

    logger.info(f"Input:\n{json.dumps(raw, indent=2)}")
    logger.info(f"Final Contract Output (took {(end_time - start_time)*1000:.2f}ms):")
    logger.info(json.dumps(result, indent=2))
