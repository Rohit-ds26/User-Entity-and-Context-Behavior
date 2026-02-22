from .feature_extractor import UserFeatures
from collections import Counter

KNOWN_PRODUCTS = ["card", "loan", "insurance"]
ACTIVE_BOOST = 1.1
REPEAT_BOOST = 0.05
DECAY = 0.98


def compute_boost(features: UserFeatures) -> dict:
    """
    Compute boost map based on user features.
    
    Logic:
    - Active product gets BASE + extra mentions boost.
    - Other mentioned products get 1.0 + extra mentions boost.
    - Non-mentioned products get decay.
    """
    # Count mentions of known products in tokens
    mentions = Counter()
    for tokens in features.query_tokens:
        for p in KNOWN_PRODUCTS:
            if p in tokens:
                mentions[p] += 1

    boost_map = {}
    reasons = []

    for p in KNOWN_PRODUCTS:
        key = f"product:{p}"
        count = mentions.get(p, 0)
        
        if p == features.active_product:
            # Rule: active product boost
            # If mentioned 1 time, it's just ACTIVE_BOOST.
            # If mentioned >1 time, it adds REPEAT_BOOST per extra mention.
            boost = round(ACTIVE_BOOST + max(0, count - 1) * REPEAT_BOOST, 4)
            boost_map[key] = boost
            if boost > 1.0:
                reasons.append(f"active_product_{p}")
        elif count > 0:
            # Rule: repeated queries/mentions
            boost = round(1.0 + (count - 1) * REPEAT_BOOST, 4) if count > 1 else 1.0
            boost_map[key] = boost
            if boost > 1.0:
                reasons.append(f"repeated_mentions_{p}")
        else:
            boost_map[key] = DECAY

    return {
        "boost_map": boost_map,
        "reasons": reasons
    }
