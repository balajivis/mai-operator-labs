# -*- coding: utf-8 -*-
"""Lab 1 — Hello, Two Models (interactive CLI tutor)

Modern AI Pro · AI Operator (Level 1) · Practice piece 1 of 10

Run it as a guided walkthrough:   python labs/lab_1.py
  · each STAGE explains itself, waits for you (Enter), runs, then shows status
  · Enter = run · s = skip · q = quit
Piped / non-interactive (e.g. CI) auto-runs every stage.

The mission: make your FIRST model calls — one to the hosted class model (your
mai_ key), one to the model on your own laptop (Ollama) — and read the meter
that tracks what it all costs. Every later lab builds on these three moves:
call, compare, count.
"""

# ── path shim: the lab lives in labs/, the client kit lives in practice/ ──────
import json
import pathlib
import sys
import urllib.error
import urllib.request

_here = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_here.parent / "practice"))

import modernai                       # the one-file client: complete() · ask() · usage()
from tutor import Tutor, Stage, Spinner, say, note, panel, bold, dim, green, yellow

# ── shared state between stages ───────────────────────────────────────────────
meter_start: dict = {}                # usage() snapshot from stage 1
QUESTION = "In two sentences: what is a large language model?"


# ═══ STAGE 1 · your key & the meter ═══════════════════════════════════════════
def stage_key():
    d = modernai.usage(quiet=True)
    calls = d.get("calls", d.get("month_calls", 0))
    tokens = d.get("tokens", d.get("month_tokens", 0))
    meter_start.update(calls=calls, tokens=tokens)
    panel("your meter, before this lab", (
        f"used so far : {calls:,} calls · {tokens:,} tokens\n"
        f"your budget : {d['cap_calls']:,} calls · {d['cap_tokens']:,} tokens (this level's key)"
    ))
    note("that worked = your key is valid. Every lab starts and ends by reading this meter.")


# ═══ STAGE 2 · your first model call ══════════════════════════════════════════
def stage_first_call():
    with Spinner("asking the hosted model"):
        answer = modernai.complete(QUESTION)
    panel("the model's answer", answer)
    say("""
        One line of Python — `modernai.complete(question)` — sent your text to a
        production language model and returned its answer. Under the hood it is the
        industry-standard chat-completions API; graduating to any other provider
        later is changing two strings (the key and the URL). That is the point.
    """)


# ═══ STAGE 3 · ask twice — why answers differ ═════════════════════════════════
def stage_variance():
    with Spinner("same question, twice"):
        a1 = modernai.complete(QUESTION)
        a2 = modernai.complete(QUESTION)
    panel("run A", a1)
    panel("run B", a2)
    same = "identical" if a1.strip() == a2.strip() else "similar — but not identical"
    note(f"the two answers are {same}.")
    say("""
        Models SAMPLE their words — each token is drawn from a probability
        distribution, so the same question rarely produces the same sentence twice.
        As an operator you don't fight that with knobs; you fight it with
        CONSTRAINTS. Watch what a template does:
    """)
    constrained = ("Answer in EXACTLY this template, nothing else:\n"
                   "DEFINITION: <one sentence>\nTRAINED ON: <three words>\n\n" + QUESTION)
    with Spinner("same question, template-constrained, twice"):
        c1 = modernai.complete(constrained)
        c2 = modernai.complete(constrained)
    panel("constrained run A", c1)
    panel("constrained run B", c2)
    note("the SHAPE is now stable even when the words vary — that is prompt-driven control,")
    note("and it is Lab 3 (structured outputs) in one glimpse.")


# ═══ STAGE 4 · the model on YOUR laptop ═══════════════════════════════════════
def stage_local():
    req = urllib.request.Request(
        "http://localhost:11434/api/generate",
        data=json.dumps({"model": "llama3.2", "prompt": QUESTION, "stream": False}).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with Spinner("asking llama3.2 on this machine"):
            with urllib.request.urlopen(req, timeout=120) as r:
                answer = json.loads(r.read().decode())["response"]
    except (urllib.error.URLError, OSError):
        note("Ollama isn't running here — start it with:  ollama run llama3.2")
        note("(skippable: the hosted model covers everything; local is the comparison, not a requirement)")
        return
    panel("llama3.2 (local) says", answer.strip())
    say("""
        Same question, no key, no network, no cost — a 2 GB model running on your
        own hardware. Notice the answer is rougher than the hosted one: that gap
        (quality vs cost vs privacy) is THE deployment decision you'll make as an
        operator, and you just measured it firsthand.
    """)


# ═══ STAGE 5 · what did this lab cost? ════════════════════════════════════════
def stage_cost():
    d = modernai.usage(quiet=True)
    calls = d.get("calls", d.get("month_calls", 0))
    tokens = d.get("tokens", d.get("month_tokens", 0))
    dc, dt = calls - meter_start.get("calls", 0), tokens - meter_start.get("tokens", 0)
    panel("this lab's bill", (
        f"calls this lab  : {dc}\n"
        f"tokens this lab : {dt:,}\n"
        f"remaining       : {d['cap_calls'] - calls:,} calls · {d['cap_tokens'] - tokens:,} tokens"
    ))
    say(f"""
        At typical hosted prices (~$1 per million tokens at this tier) this whole
        lab cost about ${max(dt, 1) / 1_000_000:.4f}. Tokens — not calls — are the unit
        of spend everywhere in AI. You will price a real workload in the capstone;
        this is the habit: check the meter, know your burn.
    """)


# ═══ STAGE 6 · free play ══════════════════════════════════════════════════════
def stage_freeplay():
    from tutor import TTY_IN
    if not TTY_IN:
        note("non-interactive run — skipping free play.")
        return
    say("Your turn. Ask the hosted model anything (Enter on an empty line to finish).")
    while True:
        try:
            q = input(f"  {yellow('you ›')} ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not q:
            break
        with Spinner("thinking"):
            a = modernai.complete(q)
        print(f"\n  {green('model ›')} {a}\n")


# ═══ the lab ══════════════════════════════════════════════════════════════════
LAB = Tutor(
    title="Lab 1 · Hello, Two Models",
    tagline="Modern AI Pro · AI Operator · your first calls, hosted and local",
    mission="""
        Three moves every operator makes daily: CALL a model from code, COMPARE
        two models on the same question, and COUNT what it cost. You'll do all
        three in the next ten minutes — with the hosted class model (your mai_
        key) and the llama on your own laptop from setup.
    """,
    stages=[
        Stage("Your key & the meter",            "Prove the key works and read your budget — no model call yet.", stage_key, "0"),
        Stage("Your first model call",           "One line of Python → a production LLM answers you.", stage_first_call, "1"),
        Stage("Ask twice — why answers differ",  "Sampling makes answers vary; templates make them dependable.", stage_variance, "4"),
        Stage("The model on YOUR laptop",        "Same question to llama3.2 via Ollama — free, private, rougher.", stage_local, "0"),
        Stage("What did this lab cost?",         "Meter delta → tokens are the unit of spend. Know your burn.", stage_cost, "0"),
        Stage("Free play",                       "The model is yours — ask it anything before you go.", stage_freeplay, "n"),
    ],
    outro="""
        Shipped: you called a hosted model and a local one from Python, saw why
        answers vary and how templates tame them, and read your own meter. Next —
        Lab 2: prompt patterns that work (bring one task from your real job).
    """,
)

if __name__ == "__main__":
    LAB.run(provider_line=f"provider: Modern AI Pro class proxy · {modernai.BASE_URL}")
