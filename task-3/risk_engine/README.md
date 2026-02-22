# Risk & Anomaly Rule Engine

A deterministic, rule-based risk scoring and anomaly detection engine built as part of the **User Entity and Context Behaviour** assignment.

---

## 📌 What Is This?

The **Risk & Anomaly Rule Engine** takes a user's session context and computes a **risk modifier** (how much riskier than normal this session is) and an **anomaly flag** (whether automatic intervention or escalation is needed).

```
User Session Data  →  Risk Rule Engine  →  Risk Modifier + Anomaly Flag  →  Fraud/Auth System
```

---

## ❓ Why Do We Need This?

In banking and fintech systems, certain session signals indicate suspicious or risky behaviour — a login from a new device at 2AM from a different country is very different from a regular 9AM login. Instead of relying on expensive ML models for every request, a deterministic rule engine provides **instant, explainable, auditable risk scoring**.

---

## ⚙️ How It Works — Architecture

```
┌──────────────────────────────────────────────────────────┐
│                    compute_risk()                        │
│                                                          │
│  Input: session dict                                     │
│    ├── risk_profile               (str)                  │
│    ├── failed_auth_attempts_last_24h  (int)              │
│    ├── device_change_flag         (bool)                 │
│    ├── geo_pattern                (dict)                 │
│    └── time_of_day                (str HH:MM)            │
│                                                          │
│  Step 1: Parse and validate all fields                   │
│  Step 2: Apply 5 scoring rules (additive)                │
│  Step 3: Cap modifier at 1.5                             │
│  Step 4: Evaluate anomaly flag conditions                │
│  Step 5: Collect reasons list                            │
│                                                          │
│  Output: risk_modifier, anomaly_flag, reasons            │
└──────────────────────────────────────────────────────────┘
```

### Scoring Rules

| Rule | Condition | Modifier |
|------|-----------|----------|
| **1** | `risk_profile` == `"high"` | +**0.15** |
| **2** | `failed_auth_attempts_last_24h` ≥ 3 | +**0.20** |
| **3** | `device_change_flag` == `true` | +**0.15** |
| **4** | `geo_pattern.usual_country` ≠ `current_country` | +**0.20** |
| **5** | `time_of_day` between 01:00 and 03:59 | +**0.10** |

- **Base modifier:** `1.0`
- **Maximum cap:** `1.5`
- All rules are additive and stack together.

### Anomaly Flag Conditions

`anomaly_flag = True` if **any** of these are true:
- Geo mismatch detected
- Device changed AND risk profile is `"high"`
- Failed auth attempts ≥ 3

---

## 📁 Project Structure

```
task-3/
└── risk_engine/
    ├── __init__.py
    ├── risk_rules.py        ← Core engine (all logic lives here)
    └── tests/
        ├── __init__.py
        ├── test_data.py     ← 7 named test cases with expected outputs
        └── test_risk.py     ← 17 unit tests (parametrised + edge cases)
```

---

## 📥 Input Example

```json
{
  "risk_profile": "high",
  "failed_auth_attempts_last_24h": 3,
  "device_change_flag": true,
  "geo_pattern": {
    "usual_country": "IN",
    "current_country": "US"
  },
  "time_of_day": "02:30"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `risk_profile` | `string` | No | `low`, `medium`, or `high` |
| `failed_auth_attempts_last_24h` | `int` | No | Number of failed logins in last 24h |
| `device_change_flag` | `bool` | No | `true` if user is on a new/unrecognised device |
| `geo_pattern` | `dict` | No | `usual_country` and `current_country` country codes |
| `time_of_day` | `string` | No | Current time in `HH:MM` format |

---

## 📤 Output Example

```json
{
  "risk_modifier": 1.5,
  "anomaly_flag": true,
  "reasons": [
    "high_risk_profile",
    "failed_auth_attempts",
    "device_change",
    "geo_mismatch",
    "late_night_activity"
  ]
}
```

| Field | Type | Description |
|-------|------|-------------|
| `risk_modifier` | `float` | Final risk multiplier between 1.0 and 1.5 |
| `anomaly_flag` | `bool` | Whether this session is classified as anomalous |
| `reasons` | `list[str]` | Human-readable list of rules that fired |

---

## 🔁 More Examples

### Example 2 — Geo mismatch only
```json
// Input
{ "geo_pattern": { "usual_country": "IN", "current_country": "GB" } }

// Output
{ "risk_modifier": 1.20, "anomaly_flag": true, "reasons": ["geo_mismatch"] }
```

### Example 3 — Clean session
```json
// Input
{ "risk_profile": "low", "time_of_day": "11:00" }

// Output
{ "risk_modifier": 1.00, "anomaly_flag": false, "reasons": [] }
```

### Example 4 — Late night only (no anomaly)
```json
// Input
{ "time_of_day": "03:15" }

// Output
{ "risk_modifier": 1.10, "anomaly_flag": false, "reasons": ["late_night_activity"] }
```

---

## 🚀 How to Run

### Interactive Mode
```bash
python task-3/risk_engine/risk_rules.py
```

### Run Tests
```bash
python -m pytest task-3/risk_engine/tests/ -v
```

### Use as a Module
```python
from risk_engine.risk_rules import compute_risk

result = compute_risk({
    "risk_profile": "high",
    "failed_auth_attempts_last_24h": 3,
    "device_change_flag": True,
    "geo_pattern": {"usual_country": "IN", "current_country": "US"},
    "time_of_day": "02:30",
})
import logging
logging.info(result)
```

---

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------|
| Python 3.7+ | Core language |
| `re` | Time string parsing |
| `typing` | Type hints for clean API |
| `logging` | Industrial standard output |
| `pytest` | Unit testing framework |
| No external dependencies | Zero pip installs needed |

---

## 📊 Test Coverage Summary

| Test | What It Verifies |
|------|-----------------|
| `test_risk_cases` (7 cases) | All rules, combinations, cap, and empty input |
| `test_modifier_never_exceeds_cap` | Score never exceeds 1.5 |
| `test_modifier_floor_is_base` | Score never drops below 1.0 |
| `test_output_has_all_keys` | Output always has all 3 keys |
| `test_anomaly_flag_on_geo_mismatch` | Geo mismatch alone triggers anomaly |
| `test_anomaly_flag_on_failed_attempts` | 3+ failures trigger anomaly |
| `test_anomaly_flag_device_change_high_risk` | Device + high risk triggers anomaly |
| `test_no_anomaly_clean_session` | Safe sessions return no anomaly |
| `test_late_night_boundary_01_00` | 01:00 is within late night window |
| `test_not_late_night_at_04_00` | 04:00 is outside late night window |
| `test_invalid_input_type` | TypeError on non-dict input |

**Result: 17/17 tests passed ✅**

---

## � System Limitations

1.  **Binary Geographic Check**: The engine only identifies if countries differ. It does **not** handle "border-hopping" logic (e.g., EU countries) or VPN detection.
2.  **Hard Modifier Cap**: The risk score is strictly capped at **1.5**, even if multiple severe flags (Geo mismatch + 5 failed attempts + Device change) occur simultaneously.
3.  **No Dynamic Thresholds**: Failed attempt thresholds (e.g., 3) and time windows (01:00-04:00) are hardcoded and do not adapt based on individual user history.
4.  **Static Anomaly Rules**: Anomaly flags are triggered by a fixed set of OR/AND conditions. The system cannot "learn" new anomaly patterns automatically.
5.  **Timestamp Dependency**: The engine expects a pre-parsed `HH:MM` string. It cannot independently handle date-time objects or UTC conversions.

---

## �🔮 Future Improvements

- [ ] Load scoring weights from a config file (`.yaml` / `.json`)
- [ ] Add `account_age_days` rule (new accounts = higher risk)
- [ ] Add velocity rule (many requests in short time = risk boost)
- [ ] Add REST API wrapper (FastAPI) to serve risk scores over HTTP
- [ ] Support configurable anomaly flag logic via rules config

---

## 👤 Author

Built as part of the **User Entity and Context Behaviour** assignment — Task 3 of the Context Intelligence Module.
