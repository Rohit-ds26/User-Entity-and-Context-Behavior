# Context Boost Engine

A lightweight, rule-based intent scoring engine that adjusts product relevance scores based on real-time user context — built as part of a **User Entity and Context Behaviour** assignment.

---

## 📌 What Is This?

The **Context Boost Engine** is a pure Python module that takes a user's current session context (active product, account status, recent queries) and outputs a **boost map** — a set of multipliers that tell a downstream AI system how relevant each product is for this particular user, right now.

It is a component that sits between a **user session layer** and an **intent ranking / NLP layer** in a conversational AI pipeline.

```
User Session Data  →  Context Boost Engine  →  Adjusted Intent Scores  →  AI Response
```

---

## ❓ Why Do We Need This?

In banking and fintech chatbots, users often ask vague questions like:

> *"What is my balance?"*
> *"Can I increase my limit?"*

Without context, the AI has no way to know if the user means their **credit card**, **loan account**, or **insurance policy**.

Instead of retraining an ML model every time user behaviour changes, the Context Boost Engine provides **real-time, rule-based personalisation** — fast, transparent, and fully explainable.

---

## 🌍 Where Is It Used?

| Domain | Use Case |
|--------|----------|
| **Banking Chatbots** | Prioritise card/loan intents based on active products |
| **Insurance Portals** | Boost insurance queries if user recently viewed policies |
| **E-commerce** | Boost product category scores based on browsing history |
| **Telecom** | Adjust plan recommendations based on active subscription |
| **Healthcare Apps** | Surface relevant service based on recent appointments |

---

## ⚙️ How It Works — Architecture

```
┌─────────────────────────────────────────────┐
│              compute_boost_map()            │
│                                             │
│  Input: context dict                        │
│    ├── active_product  (str)                │
│    ├── account_status  (str)                │
│    └── recent_queries  (list of str)        │
│                                             │
│  Step 1: Validate input                     │
│  Step 2: Count product mentions in queries  │
│  Step 3: Apply Rules (in order)             │
│    ├── Rule 1 → active product  × 1.1      │
│    ├── Rule 2 → repeated queries  +0.05    │
│    └── Rule 3 → everything else  × 0.98   │
│                                             │
│  Output: boost_map dict                     │
└─────────────────────────────────────────────┘
```

### Rules Explained

| Rule | Condition | Effect |
|------|-----------|--------|
| **1** | `active_product` matches a known product | Boost × **1.1** |
| **2** | Product mentioned >1× in `recent_queries` | +**0.05** per extra mention |
| **3** | No rule matched | Decay × **0.98** |

Rules **stack** — if the active product is also mentioned repeatedly in queries, both boosts apply.

---

## 📁 Project Structure

```
context_engine/
├── __init__.py
├── context_boost.py        ← Core engine (all logic lives here)
└── tests/
    ├── __init__.py
    ├── test_data.py        ← 7 test cases with expected outputs
    └── test_boost.py       ← 11 unit tests (parametrised + edge cases)
```

---

## 📥 Input Example

```json
{
  "active_product": "card",
  "account_status": "active",
  "recent_queries": [
    "check credit card balance",
    "increase credit limit"
  ]
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `active_product` | `string` | No | Product the user currently holds (`card`, `loan`, `insurance`) |
| `account_status` | `string` | No | `active` or `inactive` (reserved for future rules) |
| `recent_queries` | `list[str]` | No | Recent user queries/searches in this session |

---

## 📤 Output Example

```json
{
  "boost_map": {
    "product:card": 1.1,
    "product:loan": 0.98,
    "product:insurance": 0.98
  }
}
```

The boost map is consumed by a downstream intent ranker to weight its scores before returning a response.

---

## 🔁 More Input / Output Examples

### Example 2 — Loan user with repeated queries
```json
// Input
{
  "active_product": "loan",
  "recent_queries": ["home loan EMI", "loan interest rate", "personal loan"]
}

// Output
{
  "boost_map": {
    "product:card": 0.98,
    "product:loan": 1.2,
    "product:insurance": 0.98
  }
}
```
> `loan` = active boost 1.1 + 2 extra mentions × 0.05 = **1.2**

---

### Example 3 — No context provided
```json
// Input
{}

// Output
{
  "boost_map": {
    "product:card": 0.98,
    "product:loan": 0.98,
    "product:insurance": 0.98
  }
}
```

---

## 🚀 How to Run

### Interactive Mode (type your own input)
```bash
python context_engine/context_boost.py
```
The CLI will prompt you for `active_product`, `account_status`, and your recent queries one by one.

### Run Tests
```bash
python -m pytest context_engine/tests/ -v
```

### Use as a Module
```python
from context_engine.context_boost import compute_boost_map

result = compute_boost_map({
    "active_product": "insurance",
    "recent_queries": ["term insurance", "life insurance policy"]
})
import logging
logging.info(result)
```

---

## ⚠️ Challenges Faced

| Challenge | How It Was Solved |
|-----------|-------------------|
| Stacking rules without conflicts | Applied Rule 1 and Rule 2 together in a single pass per product |
| Float precision issues | Used `round(..., 4)` to avoid Python floating-point noise (e.g. `1.1000000001`) |
| Unknown `active_product` values | Engine silently ignores unrecognised products — no crash, just decay |
| Keeping the engine stateless | No database, no global state — pure function, same input always gives same output |
| Input validation without bloat | Two inline checks catch the most common mistakes (wrong types) |

---

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------|
| Python 3.7+ | Core language |
| `collections.Counter` | Efficient product mention counting |
| `logging` | Industrial standard output |
| `pytest` | Unit testing framework |
| No external dependencies | Zero pip installs needed |

---

## 📊 Test Coverage Summary

| Test | What It Verifies |
|------|-----------------|
| `test_boost_cases` (7 cases) | All rules across all scenarios via parametrised data |
| `test_output_has_all_products` | boost_map always has an entry for every known product |
| `test_stacked_boost` | Rules 1 + 2 combine correctly |
| `test_invalid_context_type` | TypeError on non-dict input |
| `test_invalid_recent_queries` | ValueError when queries is not a list |

**Result: 11/11 tests passed ✅**

---

## 🔮 Future Improvements

- [ ] Add `account_status` rule (e.g. inactive account → decay all scores)
- [ ] Load `KNOWN_PRODUCTS` and boost values from a config file (`.yaml` / `.json`)
- [ ] Add REST API wrapper (FastAPI) to serve boost maps over HTTP
- [ ] Extend to support multi-intent queries (e.g. "card AND loan together")

---

## 👤 Author

Built as part of the **User Entity and Context Behaviour** assignment — Task 1 of the Context Intelligence Module.
