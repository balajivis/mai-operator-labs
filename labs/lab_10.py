# -*- coding: utf-8 -*-
"""Lab 10 — Project VI · The AI Application Design Doc (interactive CLI tutor)

Modern AI Pro · AI Operator (Level 1) · the capstone artefact

Run it as a guided walkthrough:   python labs/lab_10.py

The mission: the artefact you bring home. Nine labs taught you five patterns —
chatbot, tool-using agent, semantic search, enterprise RAG, SQL intelligence.
This lab turns them on YOUR organisation: a complete design doc — use case,
architecture, data flow, cost estimate, risks & guardrails, 30-day roadmap —
drafted with the model, section by section, and written to my_design_doc.md.
That file is what your pair reviews and attests. It is the credential's third leg.
"""

# ── path shim ─────────────────────────────────────────────────────────────────
import datetime
import pathlib
import sys

_here = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_here.parent / "practice"))

import modernai
from tutor import Tutor, Stage, Spinner, say, note, panel, yellow

DOC_FILE = _here.parent / "my_design_doc.md"     # your artefact — repo root, next to README

# The five patterns you now own, and where you built each one.
PATTERNS = """\
1. Production Chatbot        (Lab 5) — conversation, memory, persona
2. Tool-using Agent          (Lab 6) — live data, function calling
3. Semantic Search           (Lab 7) — find by meaning across documents
4. Enterprise RAG            (Lab 8) — grounded answers + access control + audit
5. SQL Intelligence          (Lab 9) — plain-English questions over a database"""

# Canned inputs so a piped/CI run produces a complete example doc.
DEFAULTS = {
    "org": "a 40-person property management company",
    "task": "tenants email maintenance requests that sit unread for days; we want them triaged, "
            "answered from our policy documents, and urgent ones escalated the same hour",
    "volume": "about 60 emails a day",
    "sensitivity": "tenant names and addresses appear in emails; lease documents are confidential",
}

state = {"doc": {}, "inputs": dict(DEFAULTS)}


def draft(section: str, prompt: str) -> str:
    out = modernai.complete(prompt, max_tokens=700)
    state["doc"][section] = out.strip()
    return out.strip()


def brief() -> str:
    i = state["inputs"]
    return (f"Organisation: {i['org']}\nProblem: {i['task']}\nVolume: {i['volume']}\n"
            f"Data sensitivity: {i['sensitivity']}")


# ═══ STAGE 1 · what you're writing, and why it's the credential ═══════════════
def stage_anatomy():
    say("""
        Projects I–V were code. Project VI is the document that gets AI SHIPPED
        at a real organisation — because in every company, the design doc is
        what turns "cool demo" into budget, sign-off, and a roadmap. Yours has
        seven sections, and you already own every skill they need:
    """)
    panel("the seven sections", (
        "1. Use case & success metric      ← say the problem like an operator\n"
        "2. Users & access roles           ← Lab 8's RBAC thinking\n"
        "3. Architecture — pattern choice  ← pick from your five patterns\n"
        "4. Data flow                      ← Lab 6/8/9's request→tool→answer loops\n"
        "5. Cost estimate                  ← Lab 1's meter + Lab 4's forecasting\n"
        "6. Risks & guardrails             ← leaks, write-guards, honesty floors\n"
        "7. 30-day roadmap                 ← ship small, measure, widen"))
    panel("your pattern shelf", PATTERNS)
    note("finish this lab and my_design_doc.md exists; your PAIR reviews and attests it —")
    note("that attested doc + the exam + the sim are the three legs of the L1 credential.")


# ═══ STAGE 2 · the use case, sharpened ════════════════════════════════════════
def stage_usecase():
    from tutor import TTY_IN
    if TTY_IN:
        say("""
            Four questions about YOUR world. (Enter keeps the worked example — a
            property-management company drowning in maintenance email.)
        """)
        try:
            for key, q in [("org", "Your organisation (size + what it does)"),
                           ("task", "The task AI should take over (what hurts today?)"),
                           ("volume", "Rough volume (per day/week)"),
                           ("sensitivity", "What's sensitive in the data?")]:
                v = input(f"  {yellow(q + ' ›')} ").strip()
                if v:
                    state["inputs"][key] = v
        except (EOFError, KeyboardInterrupt):
            print()
    with Spinner("sharpening into an operator's use-case statement"):
        out = draft("1. Use Case & Success Metric",
            f"{brief()}\n\nWrite the 'Use Case & Success Metric' section of an AI design doc for this. "
            "Format: PROBLEM (2 sentences, concrete) · USERS (who touches it) · SUCCESS METRIC "
            "(one measurable number with a target and a deadline). No fluff.")
    panel("section 1 · use case & success metric", out)
    note("a success metric with a NUMBER is what separates a design doc from a wish.")


# ═══ STAGE 3 · architecture & data flow ═══════════════════════════════════════
def stage_architecture():
    with Spinner("choosing the pattern (and rejecting the others)"):
        out = draft("2. Architecture — Pattern Choice",
            f"{brief()}\n\nFrom exactly these five patterns:\n{PATTERNS}\n\n"
            "Write the 'Architecture' section: which pattern(s) fit (usually one primary + one supporting), "
            "WHY in plain language, and — just as important — name one pattern that does NOT fit and why. "
            "Keep it under 150 words.")
    panel("section 2 · architecture", out)
    with Spinner("drawing the data flow"):
        out = draft("3. Data Flow",
            f"{brief()}\nChosen architecture:\n{state['doc']['2. Architecture — Pattern Choice']}\n\n"
            "Write the 'Data Flow' section as a numbered list of at most 7 steps, from the moment a "
            "request arrives to the moment a human sees the result. Mark the ONE step where a human "
            "approves before anything irreversible happens (Lab 8's lesson).")
    panel("section 3 · data flow", out)


# ═══ STAGE 4 · the cost estimate — real arithmetic ════════════════════════════
def stage_cost():
    say("""
        The section executives read first. You learned the unit (tokens, Lab 1)
        and the method (workload forecasting, Lab 4) — the model drafts the
        estimate, and the code checks the arithmetic like an operator would:
    """)
    with Spinner("estimating"):
        out = draft("4. Cost Estimate",
            f"{brief()}\n\nWrite the 'Cost Estimate' section. Assume ~2,000 tokens per AI call "
            "(prompt + answer) at $1 per million tokens, and estimate calls per item processed "
            "(state your assumption). Show: calls/month, tokens/month, $/month, and the same at 10x "
            "volume. End with one sentence comparing that to the cost of the human time it saves.")
    panel("section 4 · cost estimate", out)
    # The operator's sanity check — never ship a cost section you didn't recompute.
    import re
    per_day = re.search(r"\d+", state["inputs"]["volume"])
    n = int(per_day.group()) if per_day else 60
    monthly = n * 30 * 3 * 2000 / 1_000_000 * 1.0   # items × 3 calls × 2k tokens × $1/M
    note(f"sanity check in code: {n}/day × 30 days × ~3 calls × 2k tokens ≈ ${monthly:,.2f}/month —")
    note("if the model's number is wildly off from yours, the model loses. Always recompute.")


# ═══ STAGE 5 · risks & guardrails + the roadmap ═══════════════════════════════
def stage_risks():
    with Spinner("risks & guardrails"):
        out = draft("5. Risks & Guardrails",
            f"{brief()}\n\nWrite the 'Risks & Guardrails' section as a table-like list of exactly 4 rows: "
            "RISK → GUARDRAIL. Draw from: sensitive-data leakage (role-based access before retrieval), "
            "wrong/invented answers (grounding + honesty floor), irreversible actions (read-only or "
            "human-approval gates), cost runaway (budgets + metering). Make each one SPECIFIC to this org.")
    panel("section 5 · risks & guardrails", out)
    with Spinner("the 30-day roadmap"):
        out = draft("6. 30-Day Roadmap",
            f"{brief()}\n\nWrite the '30-Day Roadmap' section: Week 1 (smallest useful slice, live), "
            "Week 2 (measure against the success metric), Weeks 3-4 (widen or fix). One line each, "
            "with the week-1 slice small enough that one person ships it.")
    panel("section 6 · 30-day roadmap", out)


# ═══ STAGE 6 · assemble the artefact ══════════════════════════════════════════
def stage_assemble():
    today = datetime.date.today().isoformat()
    doc = [f"# AI Application Design Doc\n",
           f"*Modern AI Pro · AI Operator (L1) · Project VI — drafted {today}*\n",
           f"**Organisation:** {state['inputs']['org']}\n"]
    for section, text in state["doc"].items():
        doc.append(f"\n## {section}\n\n{text}\n")
    doc.append("\n---\n\n## Attestation\n\n"
               "| | |\n|---|---|\n"
               "| Author | _your name_ |\n"
               "| Pair reviewer | _their name — reviews for: metric is measurable · guardrails are specific · week-1 slice is real_ |\n"
               "| Reviewed on | _date_ |\n")
    DOC_FILE.write_text("".join(doc))
    panel("written", f"{DOC_FILE}\n({len(state['doc'])} sections · {len(DOC_FILE.read_text().splitlines())} lines)")
    say("""
        Open it, make it YOURS — the model drafted, you decide. Then hand it to
        your pair: their review + signature in the attestation block is the
        pair-attested project the credential requires. Bring it to the fortnight
        review; ship the week-1 slice; that's how L1 ends with something real.
    """)


# ═══ the lab ══════════════════════════════════════════════════════════════════
LAB = Tutor(
    title="Lab 10 · Project VI — The AI Application Design Doc",
    tagline="Modern AI Pro · AI Operator · the artefact you bring home",
    mission="""
        Five patterns are on your shelf; now aim them at your own organisation.
        Section by section — use case, architecture, data flow, cost, risks,
        roadmap — you and the model draft the document that gets AI shipped
        where you work. It lands in my_design_doc.md, your pair attests it, and
        the L1 credential stands on it.
    """,
    stages=[
        Stage("The anatomy",              "Seven sections, five patterns, one artefact. Why docs ship AI.", stage_anatomy, "0"),
        Stage("The use case, sharpened",  "Your org, your pain, one measurable success metric.", stage_usecase, "1"),
        Stage("Architecture & data flow", "Pick the pattern, reject one, number the steps, mark the human gate.", stage_architecture, "2"),
        Stage("The cost estimate",        "Model drafts, YOUR code recomputes. Never ship unchecked numbers.", stage_cost, "1"),
        Stage("Risks & the roadmap",      "Four risk→guardrail rows, then a week-1 slice one person can ship.", stage_risks, "2"),
        Stage("Assemble the artefact",    "my_design_doc.md, with the pair-attestation block.", stage_assemble, "0"),
    ],
    outro="""
        Shipped: Project VI, and with it the full set — six promised projects,
        ten practice pieces, one portfolio. Edit my_design_doc.md until it's
        honest, get your pair's signature, and bring it to the review. That's
        the arc: you came to see the magic; you leave holding the blueprint.
    """,
)

if __name__ == "__main__":
    LAB.run(provider_line=f"provider: Modern AI Pro class proxy · {modernai.BASE_URL}")
