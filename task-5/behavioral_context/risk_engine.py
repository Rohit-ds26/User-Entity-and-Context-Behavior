from .feature_extractor import UserFeatures

# ── Scoring weights ──
BASE_MODIFIER          = 1.0
HIGH_RISK_BOOST        = 0.15
FAILED_AUTH_BOOST      = 0.20
DEVICE_CHANGE_BOOST    = 0.15
GEO_MISMATCH_BOOST     = 0.20
LATE_NIGHT_BOOST       = 0.10
MAX_MODIFIER           = 1.5


def compute_risk(features: UserFeatures) -> dict:
    """
    Compute risk modifier and identify anomalies.
    
    Logic matches Task 3 but uses pre-extracted features.
    """
    modifier = BASE_MODIFIER
    reasons = []

    # Rule 1: High risk profile
    if features.risk_profile == "high":
        modifier += HIGH_RISK_BOOST
        reasons.append("high_risk_profile")

    # Rule 2: Failed auth attempts
    if features.auth_failure_count >= 3:
        modifier += FAILED_AUTH_BOOST
        reasons.append("failed_auth_attempts")

    # Rule 3: Device change
    if features.device_change_flag:
        modifier += DEVICE_CHANGE_BOOST
        reasons.append("device_change")

    # Rule 4: Geo mismatch
    if features.geo_mismatch:
        modifier += GEO_MISMATCH_BOOST
        reasons.append("geo_mismatch")

    # Rule 5: Late night activity
    if features.is_late_night:
        modifier += LATE_NIGHT_BOOST
        reasons.append("late_night_activity")

    # Cap at 1.5
    modifier = round(min(modifier, MAX_MODIFIER), 2)

    # Anomaly Detection Logic
    anomaly_flag = (
        features.geo_mismatch
        or (features.device_change_flag and features.risk_profile == "high")
        or features.auth_failure_count >= 3
    )

    return {
        "risk_modifier": modifier,
        "anomaly_flag": anomaly_flag,
        "reasons": reasons
    }
