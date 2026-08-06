# AI Operator — Practice Labs

The practice kit for [Modern AI Pro](https://modernaipro.com)'s **Level 1 · AI
Operator** program: your personal practice TA and a one-file model client,
powered by the personal `mai_...` key from your welcome email. **No provider
signups, no dependencies** — Python's standard library and your key.

New here? The program: [modernaipro.com](https://modernaipro.com) · your
dashboard: [study.modernaipro.com](https://study.modernaipro.com)

## Why it exists

Level 1 is a fifteen-day arc — pre-work, one live weekend, then two mentored
weeks of daily practice. This kit is the practice half: a model you can call
from any notebook without signing up for anything, and a TA that knows *your*
class, *your* setup checklist, and *your* placement — because your key is
yours, not a shared class token. Every level's key carries a generous practice
budget (10,000 calls or 3M tokens for its two-week window) and the meter is
yours to read.

## What's inside

| File | What it is |
|---|---|
| `practice/ask.py` | **Your TA in the terminal** — interactive or one-shot; knows your enrollment, schedule, setup progress, and placement; remembers the conversation |
| `labs/lab_1.py` | **Lab 1 · Hello, Two Models** — guided CLI tutor (Enter to run each stage): first hosted call, why answers vary + template control, the Ollama comparison, and your meter. `python labs/lab_1.py` |
| `labs/lab_2.py` | **Lab 2 · Prompt Patterns That Work** — one messy task taken from vague to dependable, one move at a time (Role · Goal · Context · Template), then few-shot and a build-your-own finale. `python labs/lab_2.py` |
| `labs/lab_3.py` | **Lab 3 · Structured Outputs** — messy expense emails → schema-constrained JSON → `expenses.csv` Excel opens; honest nulls, fence-stripping, a real batch. `python labs/lab_3.py` |
| `notebooks/lab_4_ml_duo.ipynb` | **Lab 4 · The ML Duo** (notebook — open in Colab, zero installs) — train a churn classifier and READ its tree, then forecast AI spend, get burned by bad features, and fix it. Executed outputs included. |
| `notebooks/lab_7_semantic_search.ipynb` | **Lab 7 · Project III — Semantic Search** (notebook) — keyword search fails, meaning-as-vectors wins (local MiniLM, keyless): similarity, the honesty floor, and a 2D map where your corpus clusters itself. Executed outputs included. |
| `labs/lab_5.py` | **Lab 5 · Project I — Production Chatbot** — statelessness → history → context-window trimming → persistent memory → persona, then a Gradio browser UI finale (the labs' one optional `pip install`). `python labs/lab_5.py` |
| `labs/lab_6.py` | **Lab 6 · Project II — Real-time News Agent** — the model is frozen in time, so hand it a ten-line keyless news tool: watch the verbatim tool request (sometimes a parallel fan-out), answer every call id, get a cited grounded answer, then a sentiment+so-what exec briefing. `python labs/lab_6.py` |
| `labs/lab_8.py` | **Lab 8 · Project IV — Enterprise RAG** — plain RAG (retrieve·ground·cite), then the leak nobody demos, the RBAC fix (shrink the searchable set BEFORE retrieval), and an audit trail with the denials in it. `python labs/lab_8.py` |
| `labs/lab_9.py` | **Lab 9 · Project V — SQL Intelligence** — the Friday demo rebuilt: seed a real SQLite db (stdlib), schema-as-context → generated SELECTs (joins included) → narrated answers, then hostile asks vs a two-layer write guard and honest CANNOT_ANSWER limits. `python labs/lab_9.py` |
| `practice/modernai.py` | **The notebook client** — `ask()` (same TA), `complete()` (plain model call), `embed()` (meaning-vectors), `usage()` (your meter); works in Colab/Jupyter with zero installs |
| `FAQ.md` | The common fixes — read it when something errors |
| *(coming)* `labs/` 2–10 + `notebooks/` | The rest of the fortnight: prompt patterns · structured outputs · the ML duo (notebook) · the six syllabus projects |

## Setup (2 minutes)

```bash
git clone https://github.com/balajivis/mai-operator-labs.git
cd mai-operator-labs
cp .env.example .env        # then paste your MAI key into MAI_API_KEY
python practice/ask.py "am I all set for class?"
```

No git? Same files, direct download:

```bash
curl -O https://study.modernaipro.com/practice/ask.py
curl -O https://study.modernaipro.com/practice/modernai.py
```

**In a notebook** (Colab: add `MAI_API_KEY` in the secrets panel — the 🔑 icon — once):

```python
import urllib.request
urllib.request.urlretrieve("https://study.modernaipro.com/practice/modernai.py", "modernai.py")

import modernai
print(modernai.ask("What's left in my setup before class?"))
print(modernai.complete("Explain embeddings in two sentences"))
modernai.usage()
```

## Your key, your meter

Your `mai_...` key arrives in your enrollment welcome email and is personal —
don't share it. Each level comes with its own key carrying that level's
practice budget (10,000 calls or 3M tokens) across your two-week course
window; enroll in the next level and a fresh key arrives with it.
`modernai.usage()` shows where you stand anytime, and every limit message
says exactly what to do next.

Under the hood this is the standard OpenAI-compatible API — the `modernai.py`
docstring shows the 3-line official-SDK equivalent. Graduating to your own
provider key later is changing two strings. That's the point.

## Before your first class

1. The 20-minute workspace setup: **[study.modernaipro.com/learn/lessons/l1-setup](https://study.modernaipro.com/learn/lessons/l1-setup)**
2. The Level 0 primer: **[study.modernaipro.com/learn/lessons/level-0](https://study.modernaipro.com/learn/lessons/level-0)**
3. The full outline: **[Level 1 syllabus (PDF)](https://study.modernaipro.com/syllabus/level-outlines/level-l1-outline.pdf)**

Stuck? `python practice/ask.py "help me with <whatever>"` — or check [`FAQ.md`](./FAQ.md).

## Getting updates

We ship fixes and new practice material over the program:

```bash
git pull
```

## Continuing after Level 1

The ladder continues — AI Practitioner (L2) runs on the deeper
[`ai-architect-labs`](https://github.com/balajivis/ai-architect-labs) kit
(RAG · evals · MCP · trust). Everything you learn here transfers.

---

*Built by [Modern AI Pro](https://modernaipro.com) — Dr. Balaji Viswanathan.
Canonical source for the practice files; the copies at
`study.modernaipro.com/practice/` mirror this repo.*
