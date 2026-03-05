# Behavioral Orchestrator Layer

The **Behavioral Orchestrator** is the final component of the Context Intelligence Module. It serves as the single entry point that integrates the Feature Extractor with all three specialized engines (Context Boost, Stability, and Risk) to provide a unified behavioral profile for every user session.

---

## 📌 What Is This?

The Orchestrator coordinates the execution of all sub-engines in the correct order, prevents redundant data processing, and translates technical rule triggers into **human-readable explanations**.

```
Raw Input  →  [ Feature Extractor ]  →  UserFeatures  →  [ Engines 1, 2, 3 ]  →  [ Orchestrator ]  →  Unified Contract + Explanations
```

---

## ⚙️ Core Responsibilities

1.  **Normalization**: Calls the Feature Extractor to turn raw JSON into a clean `UserFeatures` object.
2.  **Engine Orchestration**: Pipes the `UserFeatures` into the Context Boost, Stability, and Risk engines.
3.  **Result Aggregation**: Combines scores, maps, and flags into the final structured output.
4.  **Natural Language Generation**: Converts internal rule reasons (e.g., `geo_mismatch`) into clear descriptions (e.g., `geographical location mismatch`).
5.  **Performance**: Optimized to execute in under **5ms** by reusing pre-tokenized features across all engines.

---

## 📁 System Architecture (Task 5)

Everything is consolidated inside the `behavioral_context` package for clean importing:

```
task-5/behavioral_context/
├── __init__.py                ← Simple package exposure
├── feature_extractor.py       ← Data extraction & normalization
├── context_boost_engine.py    ← Intent scoring logic
├── stability_engine.py        ← Session focus quantification
├── risk_engine.py             ← Risk scoring & anomaly detection
├── behavioral_orchestrator.py ← Central orchestrator & CLI
└── tests/
    └── test_orchestrator.py   ← Integration & performance tests
```

---

## 📥 Input Format

The orchestrator accepts the standard raw session dictionary:

```json
{
  "user_id": "U12345",
  "active_product": "card",
  "risk_profile": "high",
  "time_of_day": "02:30",
  "geo_pattern": {"usual_country": "IN", "current_country": "US"},
  "failed_auth_attempts_last_24h": 3,
  "recent_queries": [
    "check credit card balance",
    "card limit increase"
  ]
}
```

---

## 📤 Output (Final Contract)

Produces a flat, easy-to-consume JSON contract for the downstream auth or product systems:

```json
{
  "context_boost_map": {
    "product:card": 1.15,
    "product:loan": 0.98,
    "product:insurance": 0.98
  },
  "risk_modifier": 1.5,
  "session_stability_score": 0.6,
  "anomaly_flag": true,
  "explanation": {
    "risk_reason": "high risk user profile, login from new device, geographical location mismatch, activity during late night hours",
    "boost_reason": "active interest in card",
    "stability_reason": "consistent session focus"
  }
}
```

---

## 🚀 How to Run

### Interactive Demo
You can run the orchestrator directly to see the full system in action:
```bash
python task-5/behavioral_context/behavioral_orchestrator.py
```

### Run Integration Tests
```bash
python -m pytest task-5/behavioral_context/tests/ -v
```

### Integration in Code
```python
from behavioral_context.behavioral_orchestrator import orchestrate

raw_data = { ... }
result = orchestrate(raw_data)

if result["anomaly_flag"]:
    import logging
    logging.info(f"Risk Alert: {result['explanation']['risk_reason']}")
```

---

## ✅ Acceptance Criteria Status

| Requirement | Status | Verification Method |
|-------------|--------|---------------------|
| Proper orchestration order | ✅ Done | Logical flow in `orchestrate()` |
| No duplicated logic | ✅ Done | All engines consume shared `UserFeatures` |
| Clean return structure | ✅ Done | Exact match with final JSON contract spec |
| Readable explanations | ✅ Done | String mapping logic in orchestrator |
| Deterministic output | ✅ Done | Test suite confirms constant results |
| Under 5ms execution | ✅ Done | Perf test shows avg <0.5ms |

---

## 🛑 System Limitations (Where it fails)

While robust for rule-based logic, this system has specific limitations that should be noted for production use:

1.  **Exact Keyword Matching**: The system uses string-based tokenization. It **fails to recognize synonyms** (e.g., it detects `"loan"` but will miss `"mortgage"` or `"financing"` unless they are added to `KNOWN_PRODUCTS`).
2.  **Stateless Design**: The system only analyzes the data provided in the current "raw input" dictionary. It **does not have a memory of past sessions** or long-term historical behavior.
3.  **Manual Scaling**: All scoring weights (boosts, penalties) are hardcoded. Tuning these requires code changes rather than dynamic adjustment via a database or dashboard.
4.  **No Velocity Checking**: The system doesn't detect "burst" activity (e.g., many requests in a single second) as it lacks timestamps for individual queries.
5.  **Timezone Naive**: The late-night detection assumes the `time_of_day` provided is already in the user's local time or a consistent server time. It does not handle timezone offsets automatically.

---

## 👤 Author

Built as part of the **User Entity and Context Behaviour** assignment — Task 5 of the Context Intelligence Module.
