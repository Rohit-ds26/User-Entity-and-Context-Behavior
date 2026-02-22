# Session Stability Score Engine

A lightweight, rule-based session analysis engine that quantifies how **focused and consistent** a user's session is — built as part of a **User Entity and Context Behaviour** assignment.

---

## 📌 What Is This?

The **Session Stability Score Engine** is a pure Python module that analyses a user's sequence of queries within a session and returns a single **stability score** between `0.0` and `1.0`.

A **high score** means the user is clearly focused on one topic.  
A **low score** means the user is jumping between unrelated product topics — an unstable session.

It sits between the **session layer** and the **intent resolution / NLP layer** in a conversational AI pipeline:

```
User Session Queries  →  Session Stability Engine  →  Stability Score  →  AI Routing / Fallback
```

---

## ❓ Why Do We Need This?

In banking and fintech chatbots, users sometimes switch topics mid-session:

> First: *"What is my credit card limit?"*  
> Then: *"Can I apply for a home loan?"*  
> Then: *"Tell me about insurance plans"*

Without tracking this, the AI may keep giving answers that assume context from the wrong topic.

The Session Stability Score gives a downstream system a **confidence signal** about whether the session is coherent — helping decide when to:
- Carry forward previous context (high score)
- Reset and ask a clarifying question (low score)
- Trigger a fallback or escalation (very low score)

---



## ⚙️ How It Works — Architecture

```
┌─────────────────────────────────────────────────┐
│           compute_stability_score()             │
│                                                 │
│  Input: session dict                            │
│    └── recent_queries  (list of str)            │
│                                                 │
│  Step 1: Tokenise each query (remove stopwords) │
│  Step 2: Compare consecutive query pairs        │
│    ├── Overlap ≥ 50%  → +0.1  (focused)        │
│    └── Topic switch   → -0.2  (product switch)  │
│  Step 3: Check repeated query bonus             │
│    └── Same query ≥ 3×  → +0.1                 │
│  Step 4: Clamp to [0.0, 1.0]                    │
│                                                 │
│  Output: { "session_stability_score": float }   │
└─────────────────────────────────────────────────┘
```

### Rules Explained

| Rule | Condition | Effect |
|------|-----------|--------|
| **1** | Two consecutive queries share ≥ 50% token overlap | +**0.1** (focused pair) |
| **2** | Both queries mention a product keyword, but different ones | −**0.2** (topic switch) |
| **3** | The exact same query appears **3 or more times** in the session | +**0.1** (repeat bonus) |
| **Base** | Any session with at least one query | Starts at **0.5** |
| **Empty** | No queries provided | Returns **0.0** immediately |

Rules **stack** — a session can gain or lose points from multiple pairs.  
The final score is always clamped between `0.0` and `1.0`.

---

## 📁 Project Structure

```
task-2/
└── session_engine/
    ├── __init__.py
    ├── stability_score.py      ← Core engine (all logic lives here)
    └── tests/
        ├── __init__.py
        ├── test_data.py        ← 5 named test cases with expected scores
        └── test_stability.py   ← 9 unit tests (parametrised + edge cases)
```

---

## 📥 Input Example

```json
{
  "recent_queries": [
    "check credit card balance",
    "increase credit limit",
    "increase credit limit to 60000"
  ],
  "session_duration_seconds": 180
}
 

## 📤 Output Example

```json
{
  "session_stability_score": 0.7
}
```

The score is consumed by a downstream system to decide whether to retain or reset session context.

---

## 🔁 More Input / Output Examples

### Example 2 — Product switch (card → loan)
```json
// Input
{
  "recent_queries": ["check card balance", "apply for loan"],
  "session_duration_seconds": 60
}

// Output
{
  "session_stability_score": 0.3
}
```
> Base 0.5 − 0.2 (topic switch) = **0.3**

---

### Example 3 — Repeated query bonus
```json
// Input
{
  "recent_queries": ["check balance", "check balance", "check balance"],
  "session_duration_seconds": 90
}

// Output
{
  "session_stability_score": 0.8
}
```
> Base 0.5 + 0.1 (overlap pair 1) + 0.1 (overlap pair 2) + 0.1 (repeat bonus) = **0.8**

---

### Example 4 — Empty session
```json
// Input
{ "recent_queries": [] }

// Output
{ "session_stability_score": 0.0 }
```

---

## 🚀 How to Run

### Interactive Mode (type your own queries)
```bash
python task-2/session_engine/stability_score.py
```
The CLI will ask you to enter queries one by one and then prompt for session duration. It shows a full overlap breakdown per query pair.

### Run Tests
```bash
python -m pytest task-2/session_engine/tests/ -v
```

### Use as a Module
```python
from session_engine.stability_score import compute_stability_score

result = compute_stability_score({
    "recent_queries": [
        "check card balance",
        "increase card limit",
        "increase card limit to 50000"
    ]
})
import logging
logging.info(result)
# {"session_stability_score": 0.7}
```

 

## ⛔ Limitations — What This Engine Does NOT Do

These are honest gaps in the current implementation. The engine is rule-based and lightweight by design, so it deliberately does not handle:

| Limitation | Detail |
|------------|--------|
| **No semantic similarity** | Two queries like *"credit card balance"* and *"how much money do I have left"* mean the same thing but will score as unrelated because they share no tokens |
| **`session_duration_seconds` is ignored** | The field is accepted as input but plays no role in the score calculation |
| **No NLP / embeddings** | The engine uses exact word matching only — no synonyms, no paraphrasing detection |
| **No account status awareness** | Unlike Task 1, there is no `account_status` field that changes scoring behaviour |
| **Repeat bonus is very strict** | Requires the **exact same string** (case-insensitive) to appear 3+ times — slight rephrasing like *"check balance"* vs *"check my balance"* does not count |
| **Only consecutive pair overlap** | Non-adjacent query similarities are not considered (e.g., Q1 and Q3 are never compared) |
| **Product keyword list is fixed** | The `PRODUCT_KEYWORDS` set is hardcoded — cannot be updated via config without code changes |
| **No multi-product session support** | A session where the user legitimately wants both `card` AND `loan` info will still be penalised as a topic switch |
| **No time-awareness** | A 5-minute session and a 2-hour session with the same queries produce identical scores |
| **Single-query sessions always return 0.5** | There is no way to score a single-query session higher or lower — it is always the base score |

---

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------| 
| Python 3.7+ | Core language |
| `collections.Counter` | Counting repeated queries efficiently |
| `typing` | Type hints for readability |
| `logging` | Industrial standard output |
| `pytest` | Unit testing framework |
| No external dependencies | Zero pip installs needed |

---

## 📊 Test Coverage Summary

| Test | What It Verifies |
|------|-----------------|
| `test_cases` (5 parametrised cases) | Focused session, product switch, repeated query, empty session, single query |
| `test_score_clamped_to_one` | Score never exceeds 1.0 even with many identical queries |
| `test_score_clamped_to_zero` | Score never goes below 0.0 even with many topic switches |
| `test_output_key_present` | Output dict always contains the `session_stability_score` key |
| `test_missing_queries_key` | Returns 0.0 when `recent_queries` key is completely absent |

**Result: 9/9 tests passed ✅**

---

## 🔮 Future Improvements

- [ ] Use sentence embeddings (e.g. `sentence-transformers`) to detect semantic similarity between queries
- [ ] Factor in `session_duration_seconds` — a very long session with many switches could score differently
- [ ] Load `PRODUCT_KEYWORDS` and scoring weights from a config file (`.yaml` / `.json`)
- [ ] Add support for a `session_goal` field to anchor scoring around a declared intent
- [ ] Add REST API wrapper (FastAPI) to serve stability scores over HTTP
- [ ] Extend repeat bonus to catch near-duplicate queries using fuzzy matching

---

## 👤 Author

Built as part of the **User Entity and Context Behaviour** assignment — Task 2 of the Context Intelligence Module.
