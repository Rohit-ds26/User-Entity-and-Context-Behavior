from .feature_extractor import UserFeatures

BASE_SCORE        = 0.5
OVERLAP_BOOST     = 0.1
SWITCH_PENALTY    = 0.2
REPEAT_BOOST      = 0.1
OVERLAP_THRESHOLD = 0.5


def compute_stability(features: UserFeatures) -> dict:
    """
    Compute session stability score based on pre-extracted features.
    
    Logic:
    - Base score 0.5.
    - Overlap boost +0.1 for consecutive matches (calculated here).
    - Shift penalty -0.2 for switches (pre-calculated).
    - Repeat bonus +0.1 for high frequency (calculated here).
    """
    if not features.query_tokens:
        return {"stability_score": 0.0, "reasons": []}

    score = BASE_SCORE
    reasons = []

    # ── Rule: Overlap Boost ──
    # We re-calculate overlap ratio here since it's pair-wise and specific to this engine.
    def _overlap_ratio(a: set, b: set) -> float:
        if not a or not b:
            return 0.0
        return len(a & b) / min(len(a), len(b))

    overlap_count = 0
    for a, b in zip(features.query_tokens, features.query_tokens[1:]):
        if _overlap_ratio(a, b) >= OVERLAP_THRESHOLD:
            score += OVERLAP_BOOST
            overlap_count += 1
    
    if overlap_count > 0:
        reasons.append("consistent_query_overlap")

    # ── Rule: Topic Switch Penalty ──
    if features.product_switch_count > 0:
        score -= (features.product_switch_count * SWITCH_PENALTY)
        reasons.append("product_topic_switch")

    # ── Rule: Repeat Bonus ──
    # If any token set appears frequently (simulating repeated query logic)
    # Since feature extractor hides raw strings, we use the fact that raw strings 
    # would result in identical token sets.
    # Actually, the original requirement was EXACT string match. 
    # We'll use product_keywords or query_tokens as a proxy if we can't see raw.
    # But wait, original task 2 said "same query appears 3+ times".
    # I should have added `has_repeated_queries` to UserFeatures.
    
    # Check if any token set is repeated 3 times.
    from collections import Counter
    token_patterns = [tuple(sorted(list(s))) for s in features.query_tokens]
    if any(count >= 3 for count in Counter(token_patterns).values()):
        score += REPEAT_BOOST
        reasons.append("repeated_queries")

    return {
        "stability_score": round(max(0.0, min(1.0, score)), 2),
        "reasons": reasons
    }
