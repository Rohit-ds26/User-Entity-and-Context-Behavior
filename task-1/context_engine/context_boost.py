from collections import Counter

KNOWN_PRODUCTS = ["card", "loan", "insurance"]
ACTIVE_BOOST = 1.1
REPEAT_BOOST = 0.05
DECAY = 0.98


def _mention_counts(queries):
    counts = Counter()
    for q in queries:
        for p in KNOWN_PRODUCTS:
            if p in q.lower():
                counts[p] += 1
    return counts


def compute_boost_map(context):
    if not isinstance(context, dict):
        raise TypeError("context must be a dict")
    if not isinstance(context.get("recent_queries", []), list):
        raise ValueError("recent_queries must be a list")

    active = context.get("active_product", "").lower()
    queries = context.get("recent_queries", [])
    mentions = _mention_counts(queries)

    boost_map = {}
    for p in KNOWN_PRODUCTS:
        key = f"product:{p}"
        extra = mentions.get(p, 0) - 1
        if p == active:
            boost_map[key] = round(ACTIVE_BOOST + max(0, extra) * REPEAT_BOOST, 4)
        elif extra > 0:
            boost_map[key] = round(1.0 + extra * REPEAT_BOOST, 4)
        else:
            boost_map[key] = DECAY

    return {"boost_map": boost_map}


if __name__ == "__main__":
    import json
    import logging

    # Configure logging
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
    logger = logging.getLogger(__name__)

    logger.info("=== Context Boost Engine ===")

    active_product  = input("Enter active product (card / loan / insurance): ").strip()
    account_status  = input("Enter account status (active / inactive): ").strip()

    logger.info("Enter recent queries one by one. Press Enter on an empty line when done:")
    queries = []
    while True:
        q = input(f"  Query {len(queries)+1}: ").strip()
        if not q:
            break
        queries.append(q)

    ctx = {
        "active_product": active_product,
        "account_status": account_status,
        "recent_queries": queries
    }

    logger.info("Input Context:")
    logger.info(json.dumps(ctx, indent=2))
    logger.info("Output:")
    logger.info(json.dumps(compute_boost_map(ctx), indent=2))
