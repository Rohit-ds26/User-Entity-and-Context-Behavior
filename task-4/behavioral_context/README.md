# Feature Extractor Layer

A clean, modular input normalisation layer that accepts raw session JSON and produces a validated **UserFeatures** object consumed by all downstream engines — built as part of the **User Entity and Context Behaviour** assignment.

---

## 📌 What Is This?

The **Feature Extractor** is a pure Python module that acts as the **bridge between raw, messy user input and the clean engine layer** (Context Boost, Stability Score, Risk Engine).

```
Raw Session Input  →  Feature Extractor  →  UserFeatures Object  →  Engines (Task 1 / 2 / 3)
```

It has **no business logic** — no scoring, no rules, no decisions. Its only job is:
- Accept raw input (with missing or bad fields)
- Safely extract values
- Normalise and validate them
- Return a clean, strongly-typed `UserFeatures` object

---

## ❓ Why Do We Need This?

Tasks 1–3 assume clean, validated inputs. But in real production systems, inputs arrive from:
- Mobile apps (fields sometimes missing)
- Third-party APIs (unexpected types)
- Legacy systems (inconsistent formats)

Without a dedicated extraction layer, every engine would need its own validation logic — messy, duplicated, and hard to maintain. The Feature Extractor centralises all of that in one place.

---

## ⚙️ How It Works — Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     extract(raw)                        │
│                                                         │
│  Input: raw dict (any fields, any types)                │
│                                                         │
│  Step 1: Validate input is a dict                       │
│  Step 2: Safe-extract each field with defaults          │
│  Step 3: Normalise values                               │
│    ├── Tokenise queries (remove stop words)             │
│    ├── Detect product keywords in tokens                │
│    ├── Count product switches across consecutive queries│
│    ├── Parse time_of_day → is_late_night bool           │
│    ├── Compare geo countries → geo_mismatch bool        │
│    ├── Cast auth_failure_count safely to int            │
│    └── Normalise risk_profile to lowercase              │
│                                                         │
│  Output: UserFeatures dataclass                         │
└─────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
task-4/
└── behavioral_context/
    ├── __init__.py
    ├── feature_extractor.py    ← Core module (UserFeatures + extract())
    └── tests/
        ├── __init__.py
        └── test_features.py    ← 35 unit tests
```

---

## 📥 Input Example

```json
{
  "user_id": "U12345",
  "recent_queries": ["check balance", "increase credit limit"],
  "risk_profile": "medium",
  "time_of_day": "02:30",
  "geo_pattern": {
    "usual_country": "IN",
    "current_country": "US"
  },
  "failed_auth_attempts_last_24h": 2
}
```

Fields can be missing, null, or wrong type — the extractor handles all cases safely.

---

## 📤 Output — UserFeatures Object

```python
UserFeatures(
    product_keywords     = ["balance", "credit", "limit"],
    query_tokens         = [{"check", "balance"}, {"increase", "credit", "limit"}],
    product_switch_count = 0,
    is_late_night        = True,
    geo_mismatch         = True,
    auth_failure_count   = 2,
    risk_profile         = "medium",
    user_id              = "U12345",
    raw_query_count      = 2
)
```

| Field | Type | Description |
|-------|------|-------------|
| `product_keywords` | `list[str]` | Unique product keywords found across all queries |
| `query_tokens` | `list[set[str]]` | Tokenised set per query, stop words removed |
| `product_switch_count` | `int` | Count of consecutive query pairs that switch product topics |
| `is_late_night` | `bool` | True if `time_of_day` is between 01:00–03:59 |
| `geo_mismatch` | `bool` | True if `usual_country` ≠ `current_country` |
| `auth_failure_count` | `int` | Number of failed auth attempts |
| `risk_profile` | `str` | Normalised: `"low"`, `"medium"`, or `"high"` |
| `user_id` | `str` | Raw user ID string |
| `raw_query_count` | `int` | Total number of valid queries received |

---

## 🔒 Safety Guarantees

| Scenario | Behaviour |
|----------|-----------|
| `recent_queries` missing | Defaults to `[]` |
| `time_of_day` missing or malformed | `is_late_night = False` |
| `geo_pattern` missing or not a dict | `geo_mismatch = False` |
| `failed_auth_attempts_last_24h` is a string | Safely cast or default to `0` |
| `risk_profile` is unknown value | Defaults to `"low"` |
| `risk_profile` is uppercase | Normalised to lowercase |
| Entire input is not a dict | Raises `TypeError` |

---

## 🚀 How to Run

### Run Tests
```bash
python -m pytest task-4/behavioral_context/tests/ -v
```

### Use as a Module
```python
from behavioral_context.feature_extractor import extract

raw = {
    "user_id": "U12345",
    "recent_queries": ["check balance", "increase credit limit"],
    "risk_profile": "medium",
    "time_of_day": "02:30",
}

features = extract(raw)
import logging
logging.info(features.is_late_night)        # True
logging.info(features.product_keywords)     # ['balance', 'credit', 'limit']
logging.info(features.product_switch_count) # 0
```

---

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------|
| Python 3.7+ | Core language |
| `dataclasses` | Clean, typed UserFeatures object |
| `re` | Token extraction and time parsing |
| `typing` | Type hints throughout |
| `logging` | Industrial standard output |
| `pytest` | Unit testing framework |
| No external dependencies | Zero pip installs needed |

---

## 📊 Test Coverage Summary

| Test Group | Count | What It Covers |
|------------|-------|----------------|
| Output type check | 1 | Returns `UserFeatures` instance |
| Missing / empty fields | 7 | All fields default safely |
| Product keyword extraction | 2 | Found and not-found cases |
| Query tokens | 3 | Length, type, stop word removal |
| Product switch counting | 3 | Switch detected, no switch, single query |
| Late night detection | 5 | Boundaries at 01:00, 04:00, midday, bad format |
| Geo mismatch | 4 | Mismatch, same country, case-insensitive, bad type |
| Auth failure count | 2 | Valid int, bad string |
| Risk profile normalisation | 4 | High, case mismatch, unknown value, None |
| Invalid input type | 2 | String and list input |
| Full integration | 1 | Complete raw input with all fields |

**Result: 35/35 tests passed ✅**

---

## � System Limitations

1.  **Fixed Keyword List**: Product detection is limited to hardcoded strings. Typos (e.g., "credt card") or synonyms (e.g., "checking" for "savings") are not captured.
2.  **Basic Sanitization**: The tokeniser only handles lowercase Latin characters (`a-z`). It does not support special characters, emojis, or non-English scripts.
3.  **Strict Time Format**: Parsing relies on an exact `HH:MM` pattern. It does not support 12-hour formats (AM/PM) or full ISO timestamps.
4.  **No Range Validation**: While the extractor handles types safely, it does not check if numbers are physically possible (e.g., it accepts negative auth failures if passed as a string).
5.  **Language Dependency**: The stop word list is specifically tailored for English queries.

---

## �🔮 Future Improvements

- [ ] Add `device_change_flag` extraction
- [ ] Add `account_status` normalisation
- [ ] Load `PRODUCT_KEYWORDS` and `STOP_WORDS` from config file
- [ ] Add JSON schema validation for strict API contracts
- [ ] Extend `UserFeatures` with `session_duration_seconds` normalization

---

## 👤 Author

Built as part of the **User Entity and Context Behaviour** assignment — Task 4 of the Context Intelligence Module.
