from __future__ import annotations
from collections import Counter
from typing import Dict, List

BASE_SCORE        = 0.5
OVERLAP_BOOST     = 0.1
SWITCH_PENALTY    = 0.2
REPEAT_BOOST      = 0.1
OVERLAP_THRESHOLD = 0.5

PRODUCT_KEYWORDS = {
    "card", "credit", "loan", "insurance",
    "savings", "balance", "limit", "account",
}

STOP = {"a", "an", "the", "to", "of", "my", "i", "in", "for", "and", "is", "it"}


def _tokens(query: str) -> set:
    return {w for w in query.lower().split() if w not in STOP}


def _overlap_ratio(a: set, b: set) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / min(len(a), len(b))


def _products(tokens: set) -> set:
    return {t for t in tokens if t in PRODUCT_KEYWORDS}


def compute_stability_score(session: Dict) -> Dict[str, float]:
    queries: List[str] = session.get("recent_queries", [])

    if not queries:
        return {"session_stability_score": 0.0}

    score = BASE_SCORE
    token_sets = [_tokens(q) for q in queries]

    for a, b in zip(token_sets, token_sets[1:]):
        if _overlap_ratio(a, b) >= OVERLAP_THRESHOLD:
            score += OVERLAP_BOOST
        if _products(a) and _products(b) and not (_products(a) & _products(b)):
            score -= SWITCH_PENALTY

    if any(count >= 3 for count in Counter(q.lower().strip() for q in queries).values()):
        score += REPEAT_BOOST

    return {"session_stability_score": round(max(0.0, min(1.0, score)), 2)}


if __name__ == "__main__":
    import json, re, logging

    # Configure logging
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
    logger = logging.getLogger(__name__)

    logger.info("=== Session Stability Score ===")
    queries = []
    i = 1
    while True:
        q = input(f"  Query {i} (press Enter to finish): ").strip()
        if not q:
            break
        queries.append(q)
        i += 1
    duration = input("\nSession duration (seconds): ").strip()
    duration_int = int(re.sub(r"[^\d]", "", duration) or 0)

    session = {"recent_queries": queries, "session_duration_seconds": duration_int}
    result  = compute_stability_score(session)

    logger.info("--- Overlap Breakdown ---")
    token_sets = [_tokens(q) for q in queries]
    score = BASE_SCORE
    for idx, (a, b) in enumerate(zip(token_sets, token_sets[1:])):
        ratio   = _overlap_ratio(a, b)
        switch  = bool(_products(a) and _products(b) and not (_products(a) & _products(b)))
        shared  = a & b
        boost   = OVERLAP_BOOST if ratio >= OVERLAP_THRESHOLD else 0
        penalty = -SWITCH_PENALTY if switch else 0
        score  += boost + penalty
        logger.info(f"  Q{idx+1} → Q{idx+2}: overlap={ratio:.0%}  shared={shared or '{}'}"
                    f"  {'✅ +0.1' if boost else '❌ no boost'}  {'⚠️ -0.2 topic switch' if switch else ''}")

    logger.info(f"  Base score  : {BASE_SCORE}")
    logger.info(f"  After pairs : {round(score, 2)}")

    rep_bonus = REPEAT_BOOST if any(
        c >= 3 for c in Counter(q.lower().strip() for q in queries).values()
    ) else 0
    if rep_bonus:
        score += rep_bonus
        logger.info(f"  Repeat bonus: +{rep_bonus}")

    logger.info(f"Input:\n{json.dumps(session, indent=2)}")
    logger.info(f"Output:\n{json.dumps(result, indent=2)}")
