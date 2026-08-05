# -*- coding: utf-8 -*-
"""Lab 3 — Structured Outputs: Text → JSON → CSV (interactive CLI tutor)

Modern AI Pro · AI Operator (Level 1) · Practice piece 3 of 10

Run it as a guided walkthrough:   python labs/lab_3.py

The mission: the operator superpower — turning messy human text into clean
rows a spreadsheet can open. Free text → JSON you can parse → a schema the
model must honor → a batch of five → expenses.csv on disk. Every project
after this one (news agent, RAG, SQL) leans on today's trick.
"""

# ── path shim ─────────────────────────────────────────────────────────────────
import csv
import json
import pathlib
import sys

_here = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_here.parent / "practice"))

import modernai
from tutor import Tutor, Stage, Spinner, say, note, panel, yellow

CSV_FILE = _here / "expenses.csv"     # stage 5 writes it; open it in Excel/Numbers

# ── the running data: expense emails, messy on purpose ────────────────────────
EMAILS = [
    "hey — took the team out after the launch, dinner at Olive & Vine came to $214.60 on the corp card, thursday night",
    "Uber to the airport for the Chicago client visit: 43.80. Also expensing wifi on the flight, $12",
    "FYI I renewed our Figma seats yesterday. 3 seats x $15/mo = $45 monthly, card ending 4421",
    "printer toner + paper run this morning, staples receipt says $87.23 total",
    "conference reg for PyCon came to $399, early bird. flight TBD, will send separately",
]

SCHEMA = ("Return ONLY a JSON object with these fields:\n"
          '  vendor   : string — who was paid (null if unknown)\n'
          '  amount   : number — total in dollars (null if unknown)\n'
          '  category : one of "meals" | "travel" | "software" | "office" | "events"\n'
          '  date_hint: string — any date/time clue, verbatim (null if none)\n'
          "No markdown, no code fences, no commentary — just the JSON object.")


def extract(text: str) -> dict:
    """THE extractor — one schema-constrained call + a forgiving parse."""
    raw = modernai.complete(f"{SCHEMA}\n\nText:\n{text}")
    return parse_json(raw)


def parse_json(raw: str) -> dict:
    """Models sometimes wrap JSON in ```fences``` — strip them before parsing.
    (This forgiveness is standard practice; json.loads does the real validation.)"""
    s = raw.strip()
    if s.startswith("```"):
        s = s.split("\n", 1)[1] if "\n" in s else s
        s = s.rsplit("```", 1)[0]
    return json.loads(s)


# ═══ STAGE 1 · why free text fails ════════════════════════════════════════════
def stage_freetext():
    say("""
        Ask about an expense email in plain language and you get plain language
        back — lovely for a human, useless for a spreadsheet. Watch:
    """)
    with Spinner("free-text answer"):
        out = modernai.complete(f"What was this expense? {EMAILS[0]}")
    panel("the free-text answer", out)
    note("now imagine 500 of these. You can't sum a paragraph, sort a sentence, or")
    note("chart an anecdote. Structure is what makes AI output USABLE downstream.")


# ═══ STAGE 2 · ask for JSON — and parse it ════════════════════════════════════
def stage_json():
    say("""
        Same email — but now we demand JSON and PARSE it. The moment json.loads
        succeeds, the model's answer stops being prose and becomes DATA your
        code can index into:
    """)
    with Spinner("extracting"):
        row = extract(EMAILS[0])
    panel("parsed into a Python dict", json.dumps(row, indent=2))
    note(f'row["amount"] → {row.get("amount")}  ·  row["vendor"] → {row.get("vendor")}')
    say("""
        Read `extract()` and `parse_json()` in this file — twelve lines total.
        The fence-stripping in parse_json is the one piece of real-world
        forgiveness every production extractor ships with.
    """)


# ═══ STAGE 3 · the schema is a contract ═══════════════════════════════════════
def stage_schema():
    say("""
        The schema does three jobs: names the FIELDS, fixes the TYPES, and — the
        part beginners miss — says what to do with MISSING data (null, never a
        guess). Watch it handle an email where half the fields don't exist:
    """)
    with Spinner("extracting the vague one"):
        row = extract(EMAILS[4])       # conference reg — flight "TBD"
    panel("honest nulls, forced category", json.dumps(row, indent=2))
    note("no invented vendor, no hallucinated date — the contract said null, so it's null.")
    note('and category had to be one of five allowed words: "events", not a free-form phrase.')


# ═══ STAGE 4 · the batch — five at once ═══════════════════════════════════════
def stage_batch():
    say("Now the loop — all five emails through the same extractor. This is the shape of every AI data pipeline:")
    rows = []
    for i, email in enumerate(EMAILS, 1):
        with Spinner(f"email {i}/5"):
            row = extract(email)
        row["source"] = email[:46] + "…"
        rows.append(row)
    lines = [f'{str(r.get("vendor"))[:18]:<18} {str(r.get("amount")):>8}  {str(r.get("category")):<9} {r["source"]}' for r in rows]
    panel("five emails → five rows", f'{"vendor":<18} {"amount":>8}  {"category":<9} source\n' + "\n".join(lines))
    total = sum(r["amount"] for r in rows if isinstance(r.get("amount"), (int, float)))
    note(f"and because amounts are NUMBERS now: total = ${total:,.2f} — try summing a paragraph.")
    globals()["_rows"] = rows


# ═══ STAGE 5 · expenses.csv — open it in Excel ════════════════════════════════
def stage_csv():
    rows = globals().get("_rows") or []
    if not rows:
        note("stage 4 didn't run — run it first (r to redo).")
        return
    fields = ["vendor", "amount", "category", "date_hint", "source"]
    with CSV_FILE.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    panel("written to disk", f"{CSV_FILE}\n({len(rows)} rows — double-click it: Excel/Numbers opens it directly)")
    say("""
        That's the full pipeline: messy human text → schema-constrained model →
        parsed dict → CSV any tool in your company already understands. Five
        emails today; the same 40 lines handle five thousand.
    """)


# ═══ STAGE 6 · your text, your fields ═════════════════════════════════════════
def stage_yours():
    from tutor import TTY_IN
    if not TTY_IN:
        note("non-interactive run — skipping the extract-your-own finale.")
        return
    say("""
        Your turn. Paste any messy text from your world — a support email, a
        meeting note, a job posting — then name the fields you want out of it.
    """)
    try:
        text = input(f"  {yellow('your text ›')} ").strip()
        if not text:
            note("nothing pasted — skipping.")
            return
        fields = input(f"  {yellow('fields you want (comma-separated) ›')} ").strip() or "who, what, when, amount"
    except (EOFError, KeyboardInterrupt):
        print()
        return
    schema = ("Return ONLY a JSON object with exactly these fields (use null when the text "
              f"doesn't say): {fields}. No markdown, no commentary.")
    with Spinner("extracting your fields"):
        raw = modernai.complete(f"{schema}\n\nText:\n{text}")
    try:
        panel("your extraction", json.dumps(parse_json(raw), indent=2))
    except json.JSONDecodeError:
        panel("the model broke the contract (it happens) — raw output", raw)
        note("production code retries here; run this stage again (r) and it will almost certainly parse.")


# ═══ the lab ══════════════════════════════════════════════════════════════════
LAB = Tutor(
    title="Lab 3 · Structured Outputs — Text → JSON → CSV",
    tagline="Modern AI Pro · AI Operator · the superpower every later project leans on",
    mission="""
        Five messy expense emails become a spreadsheet, live. On the way you'll
        meet the three ideas that make AI output usable by other software: ask
        for JSON, treat the schema as a CONTRACT (types, allowed values, honest
        nulls), and forgive the model's formatting quirks before parsing. The
        finale extracts fields YOU name from text YOU paste.
    """,
    stages=[
        Stage("Why free text fails",        "A lovely paragraph you cannot sum, sort, or chart.", stage_freetext, "1"),
        Stage("Ask for JSON — and parse",   "json.loads turns an answer into data. Twelve readable lines.", stage_json, "1"),
        Stage("The schema is a contract",   "Types, allowed values, and honest nulls for missing data.", stage_schema, "1"),
        Stage("The batch",                  "All five emails through one extractor — plus a real sum.", stage_batch, "5"),
        Stage("expenses.csv",               "csv.DictWriter → a file Excel opens. The pipeline completes.", stage_csv, "0"),
        Stage("Your text, your fields",     "Paste anything from your world; name the fields; extract.", stage_yours, "1"),
    ],
    outro="""
        Shipped: a working extraction pipeline — the pattern behind invoice
        processing, ticket triage, resume screening, and half of enterprise AI.
        Delete expenses.csv to reset. Next: the ML duo notebook — the two
        programs where the machine LEARNS from data instead of reading it.
    """,
)

if __name__ == "__main__":
    LAB.run(provider_line=f"provider: Modern AI Pro class proxy · {modernai.BASE_URL}")
