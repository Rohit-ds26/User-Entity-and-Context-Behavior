CASES = [
    (
        "focused_session",
        {
            "recent_queries": [
                "check balance",
                "check credit card balance",
                "increase credit limit",
                "increase credit limit to 60000",
            ],
            "session_duration_seconds": 180,
        },
        0.70,
    ),
    (
        "product_switch_penalty",
        {
            "recent_queries": ["check card balance", "apply for loan"],
            "session_duration_seconds": 60,
        },
        0.30,
    ),
    (
        "repeated_query_bonus",
        {
            "recent_queries": ["check balance", "check balance", "check balance"],
            "session_duration_seconds": 90,
        },
        0.80,
    ),
    (
        "empty_session",
        {"recent_queries": [], "session_duration_seconds": 0},
        0.0,
    ),
    (
        "single_query",
        {"recent_queries": ["loan eligibility"], "session_duration_seconds": 30},
        0.50,
    ),
]
