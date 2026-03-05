from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Set

# ── Constants ─────────────────────────────────────────────────────────────────
PRODUCT_KEYWORDS: Set[str] = {
    "card", "credit", "loan", "insurance",
    "savings", "balance", "limit", "account",
}

STOP_WORDS: Set[str] = {
    "a", "an", "the", "to", "of", "my", "i", "in",
    "for", "and", "is", "it", "me", "can", "how",
}

LATE_NIGHT_START = 1   # 01:00 inclusive
LATE_NIGHT_END   = 4   # 04:00 exclusive

VALID_RISK_PROFILES = {"low", "medium", "high"}


# ── Feature Object ────────────────────────────────────────────────────────────
@dataclass
class UserFeatures:
    """
    Clean, normalised internal feature object produced from raw session input.
    Consumed by all downstream engines (context boost, stability score, risk).
    No business logic lives here — only extracted and normalised values.
    """
    # Query-derived features
    product_keywords: List[str] = field(default_factory=list)
    query_tokens: List[Set[str]] = field(default_factory=list)
    product_switch_count: int = 0

    # Time features
    is_late_night: bool = False

    # Geo / device features
    geo_mismatch: bool = False

    # Auth / risk features
    auth_failure_count: int = 0
    risk_profile: str = "low"
    active_product: str = ""
    device_change_flag: bool = False

    # Raw passthrough (for debugging / logging)
    user_id: str = ""
    raw_query_count: int = 0


# ── Private helpers ───────────────────────────────────────────────────────────

def _tokenise(query: str) -> Set[str]:
    """Lowercase, split, strip punctuation, remove stop words."""
    tokens = re.findall(r"[a-z]+", query.lower())
    return {t for t in tokens if t not in STOP_WORDS}


def _extract_products(tokens: Set[str]) -> Set[str]:
    return tokens & PRODUCT_KEYWORDS


def _count_product_switches(queries: List[str]) -> int:
    """
    Count consecutive query pairs where both queries mention product keywords
    but different ones — indicating a topic switch.
    """
    if len(queries) < 2:
        return 0
    token_sets = [_tokenise(q) for q in queries]
    switches = 0
    for a, b in zip(token_sets, token_sets[1:]):
        prods_a = _extract_products(a)
        prods_b = _extract_products(b)
        if prods_a and prods_b and not (prods_a & prods_b):
            switches += 1
    return switches


def _parse_hour(time_str: str) -> int | None:
    """Parse 'HH:MM' or 'H:MM' → hour int. Returns None on bad/missing input."""
    if not isinstance(time_str, str):
        return None
    m = re.match(r"^(\d{1,2}):\d{2}$", time_str.strip())
    return int(m.group(1)) if m else None


def _is_late_night(time_str: str) -> bool:
    hour = _parse_hour(time_str)
    return hour is not None and LATE_NIGHT_START <= hour < LATE_NIGHT_END


def _is_geo_mismatch(geo: Any) -> bool:
    if not isinstance(geo, dict):
        return False
    usual   = str(geo.get("usual_country", "")).strip().upper()
    current = str(geo.get("current_country", "")).strip().upper()
    return bool(usual and current and usual != current)


def _normalise_risk_profile(value: Any) -> str:
    """Normalise risk_profile to lowercase; default to 'low' if unknown."""
    if isinstance(value, str) and value.strip().lower() in VALID_RISK_PROFILES:
        return value.strip().lower()
    return "low"


def _safe_int(value: Any, default: int = 0) -> int:
    """Safely convert value to int; return default on failure."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _safe_str(value: Any, default: str = "") -> str:
    return str(value).strip() if value is not None else default


# ── Public API ────────────────────────────────────────────────────────────────

def extract(raw: Dict[str, Any]) -> UserFeatures:
    """
    Accept a raw input dict and return a clean UserFeatures object.

    All fields default safely — no KeyError, no crash on missing/bad data.
    Business logic (scoring, thresholds) belongs in the engine layer, not here.

    Args:
        raw: Raw session input dict

    Returns:
        UserFeatures: Normalised internal feature object

    Raises:
        TypeError: If raw is not a dict
    """
    if not isinstance(raw, dict):
        raise TypeError(f"Raw input must be a dict, got {type(raw).__name__}")

    # ── Queries ───────────────────────────────────────────────────────────────
    queries_raw = raw.get("recent_queries", [])
    if not isinstance(queries_raw, list):
        queries_raw = []

    queries: List[str] = [
        str(q).strip() for q in queries_raw
        if q is not None and str(q).strip()
    ]

    token_sets   = [_tokenise(q) for q in queries]
    all_products = sorted({
        kw for tokens in token_sets
        for kw in _extract_products(tokens)
    })

    # ── Time ─────────────────────────────────────────────────────────────────
    time_of_day = _safe_str(raw.get("time_of_day", ""))

    # ── Geo ───────────────────────────────────────────────────────────────────
    geo = raw.get("geo_pattern", {})

    return UserFeatures(
        product_keywords      = all_products,
        query_tokens          = token_sets,
        product_switch_count  = _count_product_switches(queries),
        is_late_night         = _is_late_night(time_of_day),
        geo_mismatch          = _is_geo_mismatch(geo),
        auth_failure_count    = _safe_int(raw.get("failed_auth_attempts_last_24h"), 0),
        risk_profile          = _normalise_risk_profile(raw.get("risk_profile")),
        active_product        = _safe_str(raw.get("active_product")).lower(),
        device_change_flag    = bool(raw.get("device_change_flag", False)),
        user_id               = _safe_str(raw.get("user_id")),
        raw_query_count       = len(queries),
    )


# ── CLI (interactive mode) ────────────────────────────────────────────────────
if __name__ == "__main__":
    import json
    import logging

    # Configure logging
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
    logger = logging.getLogger(__name__)

    logger.info("=== Feature Extractor Layer ===")

    user_id      = input("  user_id (e.g. U12345): ").strip()
    risk_profile = input("  risk_profile (low / medium / high): ").strip()
    time_of_day  = input("  time_of_day (HH:MM): ").strip()
    usual        = input("  usual_country (e.g. IN): ").strip().upper()
    current      = input("  current_country (e.g. US): ").strip().upper()
    failed_auth  = input("  failed_auth_attempts_last_24h: ").strip()

    queries = []
    i = 1
    logger.info("  Enter recent queries (press Enter on empty line to finish):")
    while True:
        q = input(f"    Query {i}: ").strip()
        if not q:
            break
        queries.append(q)
        i += 1

    raw = {
        "user_id":                       user_id,
        "risk_profile":                  risk_profile,
        "time_of_day":                   time_of_day,
        "geo_pattern": {
            "usual_country":   usual,
            "current_country": current,
        },
        "failed_auth_attempts_last_24h": int(failed_auth or 0),
        "recent_queries":                queries,
    }

    features = extract(raw)

    logger.info(f"Input:\n{json.dumps(raw, indent=2)}")
    logger.info("Extracted UserFeatures:")
    logger.info(f"  user_id              : {features.user_id}")
    logger.info(f"  risk_profile         : {features.risk_profile}")
    logger.info(f"  is_late_night        : {features.is_late_night}")
    logger.info(f"  geo_mismatch         : {features.geo_mismatch}")
    logger.info(f"  auth_failure_count   : {features.auth_failure_count}")
    logger.info(f"  raw_query_count      : {features.raw_query_count}")
    logger.info(f"  product_keywords     : {features.product_keywords}")
    logger.info(f"  product_switch_count : {features.product_switch_count}")
    logger.info(f"  query_tokens         : {[sorted(t) for t in features.query_tokens]}")
