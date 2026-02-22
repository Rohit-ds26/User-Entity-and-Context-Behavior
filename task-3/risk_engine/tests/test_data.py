CASES = [
    (
        "full_high_risk",
        {
            "risk_profile": "high",
            "failed_auth_attempts_last_24h": 3,
            "device_change_flag": True,
            "geo_pattern": {"usual_country": "IN", "current_country": "US"},
            "time_of_day": "02:30",
        },
        {
            "risk_modifier": 1.5,   # 1.0+0.15+0.20+0.15+0.20+0.10 = 1.80 → capped at 1.5
            "anomaly_flag": True,
            "reasons": [
                "high_risk_profile",
                "failed_auth_attempts",
                "device_change",
                "geo_mismatch",
                "late_night_activity",
            ],
        },
    ),
    (
        "geo_mismatch_only",
        {
            "risk_profile": "low",
            "failed_auth_attempts_last_24h": 0,
            "device_change_flag": False,
            "geo_pattern": {"usual_country": "IN", "current_country": "GB"},
            "time_of_day": "10:00",
        },
        {
            "risk_modifier": 1.20,
            "anomaly_flag": True,
            "reasons": ["geo_mismatch"],
        },
    ),
    (
        "failed_auth_only",
        {
            "risk_profile": "medium",
            "failed_auth_attempts_last_24h": 5,
            "device_change_flag": False,
            "geo_pattern": {"usual_country": "IN", "current_country": "IN"},
            "time_of_day": "09:00",
        },
        {
            "risk_modifier": 1.20,
            "anomaly_flag": True,
            "reasons": ["failed_auth_attempts"],
        },
    ),
    (
        "device_change_high_risk",
        {
            "risk_profile": "high",
            "failed_auth_attempts_last_24h": 0,
            "device_change_flag": True,
            "geo_pattern": {"usual_country": "IN", "current_country": "IN"},
            "time_of_day": "14:00",
        },
        {
            "risk_modifier": 1.30,
            "anomaly_flag": True,
            "reasons": ["high_risk_profile", "device_change"],
        },
    ),
    (
        "clean_session",
        {
            "risk_profile": "low",
            "failed_auth_attempts_last_24h": 0,
            "device_change_flag": False,
            "geo_pattern": {"usual_country": "IN", "current_country": "IN"},
            "time_of_day": "11:00",
        },
        {
            "risk_modifier": 1.00,
            "anomaly_flag": False,
            "reasons": [],
        },
    ),
    (
        "late_night_only",
        {
            "risk_profile": "low",
            "failed_auth_attempts_last_24h": 0,
            "device_change_flag": False,
            "geo_pattern": {"usual_country": "IN", "current_country": "IN"},
            "time_of_day": "03:15",
        },
        {
            "risk_modifier": 1.10,
            "anomaly_flag": False,
            "reasons": ["late_night_activity"],
        },
    ),
    (
        "empty_input",
        {},
        {
            "risk_modifier": 1.00,
            "anomaly_flag": False,
            "reasons": [],
        },
    ),
]
