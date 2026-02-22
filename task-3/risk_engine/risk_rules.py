from __future__ import annotations

import re
from typing import Dict, Any, List, Tuple

# ── Scoring weights ───────────────────────────────────────────────────────────
BASE_MODIFIER          = 1.0
HIGH_RISK_BOOST        = 0.15
FAILED_AUTH_BOOST      = 0.20
DEVICE_CHANGE_BOOST    = 0.15
GEO_MISMATCH_BOOST     = 0.20
LATE_NIGHT_BOOST       = 0.10
MAX_MODIFIER           = 1.5

LATE_NIGHT_START       = 1    # 01:00
LATE_NIGHT_END         = 4    # 04:00  (exclusive)

# ── Helpers ───────────────────────────────────────────────────────────────────

def _parse_hour(time_str: str) -> int | None:
    """Parse 'HH:MM' or 'H:MM' → hour int. Returns None on bad input."""
    if not isinstance(time_str, str):
        return None
    m = re.match(r"^(\d{1,2}):\d{2}$", time_str.strip())
    return int(m.group(1)) if m else None


def _is_geo_mismatch(geo: Dict[str, str]) -> bool:
    """True when usual_country differs from current_country (case-insensitive)."""
    if not isinstance(geo, dict):
        return False
    usual   = geo.get("usual_country", "").strip().upper()
    current = geo.get("current_country", "").strip().upper()
    return bool(usual and current and usual != current)


def _is_late_night(time_str: str) -> bool:
    hour = _parse_hour(time_str)
    return hour is not None and LATE_NIGHT_START <= hour < LATE_NIGHT_END


# ── Main engine ───────────────────────────────────────────────────────────────

def compute_risk(session: Dict[str, Any]) -> Dict[str, Any]:
    """
    Compute a risk modifier and anomaly flag from a user session dict.

    Returns:
        {
            "risk_modifier": float,   # 1.0 – 1.5, rounded to 2dp
            "anomaly_flag":  bool,
            "reasons":       list[str]
        }
    """
    if not isinstance(session, dict):
        raise TypeError(f"session must be a dict, got {type(session).__name__}")

    risk_profile    : str            = str(session.get("risk_profile", "")).lower()
    failed_attempts : int            = int(session.get("failed_auth_attempts_last_24h", 0))
    device_change   : bool           = bool(session.get("device_change_flag", False))
    geo             : Dict[str, str] = session.get("geo_pattern", {})
    time_of_day     : str            = str(session.get("time_of_day", ""))

    modifier = BASE_MODIFIER
    reasons : List[str] = []

    # ── Rule 1: High risk profile ─────────────────────────────────────────────
    if risk_profile == "high":
        modifier += HIGH_RISK_BOOST
        reasons.append("high_risk_profile")

    # ── Rule 2: Failed authentication attempts ────────────────────────────────
    if failed_attempts >= 3:
        modifier += FAILED_AUTH_BOOST
        reasons.append("failed_auth_attempts")

    # ── Rule 3: Device change ─────────────────────────────────────────────────
    if device_change:
        modifier += DEVICE_CHANGE_BOOST
        reasons.append("device_change")

    # ── Rule 4: Geo mismatch ──────────────────────────────────────────────────
    geo_mismatch = _is_geo_mismatch(geo)
    if geo_mismatch:
        modifier += GEO_MISMATCH_BOOST
        reasons.append("geo_mismatch")

    # ── Rule 5: Late night activity (01:00 – 03:59) ───────────────────────────
    if _is_late_night(time_of_day):
        modifier += LATE_NIGHT_BOOST
        reasons.append("late_night_activity")

    # ── Cap modifier ──────────────────────────────────────────────────────────
    modifier = round(min(modifier, MAX_MODIFIER), 2)

    # ── Anomaly flag ──────────────────────────────────────────────────────────
    anomaly_flag = (
        geo_mismatch
        or (device_change and risk_profile == "high")
        or failed_attempts >= 3
    )

    return {
        "risk_modifier": modifier,
        "anomaly_flag":  anomaly_flag,
        "reasons":       reasons,
    }


# ── CLI (interactive mode) ────────────────────────────────────────────────────
if __name__ == "__main__":
    import json
    import logging

    # Configure logging
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
    logger = logging.getLogger(__name__)

    logger.info("=== Risk & Anomaly Rule Engine ===")

    risk_profile    = input("  risk_profile (low / medium / high): ").strip()
    failed_attempts = input("  failed_auth_attempts_last_24h: ").strip()
    device_change   = input("  device_change_flag (true/false): ").strip().lower()
    usual_country   = input("  usual_country (e.g. IN): ").strip().upper()
    current_country = input("  current_country (e.g. US): ").strip().upper()
    time_of_day     = input("  time_of_day (HH:MM): ").strip()

    session = {
        "risk_profile":                  risk_profile,
        "failed_auth_attempts_last_24h": int(failed_attempts or 0),
        "device_change_flag":            device_change == "true",
        "geo_pattern": {
            "usual_country":   usual_country,
            "current_country": current_country,
        },
        "time_of_day": time_of_day,
    }

    result = compute_risk(session)

    logger.info(f"Input:\n{json.dumps(session, indent=2)}")
    logger.info(f"Output:\n{json.dumps(result, indent=2)}")
