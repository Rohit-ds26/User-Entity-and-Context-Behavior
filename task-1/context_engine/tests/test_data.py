CASES = [
    (
        "assignment_example",
        {"active_product": "card", "account_status": "active",
         "recent_queries": ["check credit card balance", "increase credit limit"]},
        {"product:card": 1.1, "product:loan": 0.98, "product:insurance": 0.98}
    ),
    (
        "active_loan",
        {"active_product": "loan", "recent_queries": []},
        {"product:card": 0.98, "product:loan": 1.1, "product:insurance": 0.98}
    ),
    (
        "no_context",
        {"account_status": "active"},
        {"product:card": 0.98, "product:loan": 0.98, "product:insurance": 0.98}
    ),
    (
        "repeated_query_non_active",
        {"active_product": "card",
         "recent_queries": ["loan offer", "loan EMI", "loan eligibility"]},
        {"product:card": 1.1, "product:loan": 1.1, "product:insurance": 0.98}
    ),
    (
        "active_plus_repeated",
        {"active_product": "insurance",
         "recent_queries": ["insurance premium", "life insurance", "term insurance"]},
        {"product:card": 0.98, "product:loan": 0.98, "product:insurance": 1.2}
    ),
    (
        "unknown_product",
        {"active_product": "savings", "recent_queries": []},
        {"product:card": 0.98, "product:loan": 0.98, "product:insurance": 0.98}
    ),
    (
        "empty_context",
        {},
        {"product:card": 0.98, "product:loan": 0.98, "product:insurance": 0.98}
    ),
]
