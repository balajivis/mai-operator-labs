# -*- coding: utf-8 -*-
"""Lab 2 — Prompt Patterns That Work (interactive CLI tutor)

Modern AI Pro · AI Operator (Level 1) · Practice piece 2 of 10

Run it as a guided walkthrough:   python labs/lab_2.py

The mission: take ONE realistic work task from vague to dependable by adding
the four moves — Role · Goal · Context · Template — one at a time, watching
the output sharpen at every step. Then few-shot, the pattern that teaches by
example. Bring a task from your own job for the finale.
"""

# ── path shim ─────────────────────────────────────────────────────────────────
import pathlib
import sys

_here = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_here.parent / "practice"))

import modernai
from tutor import Tutor, Stage, Spinner, say, note, panel, yellow

# ── the running scenario: real-ish customer feedback, messy on purpose ────────
FEEDBACK = """\
- "took 3 weeks to get a reply from support, had to email twice. product itself is fine"
- "LOVE the new dashboard!! but the export button 404s since tuesday"
- "pricing page says $29 but checkout charged me $35, what gives?"
- "onboarding call was super helpful, shoutout to Dana"
- "app logs me out every hour on mobile, super annoying, thinking of cancelling"
"""

TASK = "Summarize this customer feedback for my team."


def run_prompt(label: str, prompt: str) -> str:
    with Spinner(label):
        out = modernai.complete(prompt)
    panel(label, out)
    return out


# ═══ STAGE 1 · the vague ask ══════════════════════════════════════════════════
def stage_vague():
    say("""
        Here's the task everyone types on day one — no role, no goal, no shape.
        Watch what comes back: not WRONG, just generic. You couldn't paste it
        into a team channel without rewriting it.
    """)
    run_prompt("the vague ask", f"{TASK}\n\n{FEEDBACK}")
    note("readable, but: whose voice? what matters? what should anyone DO? The model guessed.")


# ═══ STAGE 2 · Role + Goal ════════════════════════════════════════════════════
def stage_role_goal():
    say("""
        Move one and two: tell it WHO to be and WHAT DONE LOOKS LIKE. A role sets
        vocabulary and judgment; a goal sets what to optimize for. Same feedback,
        two sentences added:
    """)
    run_prompt("+ role + goal", (
        "You are a customer-success lead preparing Monday's team standup.\n"
        "Goal: the team should know exactly what to fix first and why, in under a minute of reading.\n\n"
        f"{TASK}\n\n{FEEDBACK}"
    ))
    note("notice the triage instinct appear — urgency, ownership, priorities. That's the ROLE talking.")


# ═══ STAGE 3 · Context — the constraints only you know ════════════════════════
def stage_context():
    say("""
        Move three: CONTEXT — the constraints in your head the model can't guess.
        Team size, what's already known, what to exclude. This is usually the
        biggest single jump in usefulness:
    """)
    run_prompt("+ context", (
        "You are a customer-success lead preparing Monday's team standup.\n"
        "Goal: the team should know exactly what to fix first and why, in under a minute of reading.\n"
        "Context: we are a 6-person startup. The billing discrepancy is ALREADY known and being fixed — "
        "exclude it. Engineering can take at most TWO bugs this sprint. Dana reports to me; kudos should "
        "be named publicly.\n\n"
        f"{TASK}\n\n{FEEDBACK}"
    ))
    note("the answer now fits YOUR world — billing excluded, two bugs picked, Dana named.")


# ═══ STAGE 4 · Template — the exact shape back ════════════════════════════════
def stage_template():
    say("""
        Move four: TEMPLATE — the exact output shape. This is what makes a prompt
        REUSABLE: next week's feedback drops into the same prompt and the same
        shape comes out, every time.
    """)
    run_prompt("+ template (the full R·G·C·T)", (
        "You are a customer-success lead preparing Monday's team standup.\n"
        "Goal: the team should know exactly what to fix first and why, in under a minute of reading.\n"
        "Context: we are a 6-person startup. The billing discrepancy is ALREADY known and being fixed — "
        "exclude it. Engineering can take at most TWO bugs this sprint. Dana reports to me; kudos should "
        "be named publicly.\n"
        "Answer in EXACTLY this template:\n"
        "FIX THIS WEEK: <bug> — <one-line reason>\n"
        "FIX NEXT: <bug> — <one-line reason>\n"
        "WATCHING: <trend to monitor>\n"
        "KUDOS: <name> — <what for>\n\n"
        f"{TASK}\n\n{FEEDBACK}"
    ))
    say("""
        Role · Goal · Context · Template. Miss one and the model guesses; give all
        four and the output is yours. Save this prompt — it is a small piece of
        SOFTWARE now, and Lab 3 turns this idea into machine-readable JSON.
    """)


# ═══ STAGE 5 · few-shot — teach by example ════════════════════════════════════
def stage_fewshot():
    say("""
        Sometimes the shape is easier to SHOW than describe — tone especially.
        Few-shot means giving 1–3 worked examples; the model continues the
        pattern. Here: turning blunt feedback into a polite, specific reply.
    """)
    run_prompt("few-shot (two examples, then yours)", (
        "Write a support reply in the same style as these examples.\n\n"
        "Feedback: \"the export button 404s\"\n"
        "Reply: \"You're right, and thank you for catching it — the export bug is fixed as of this morning. "
        "One click on 'Export' should now download instantly. Anything else in your way?\"\n\n"
        "Feedback: \"took 3 weeks to get a reply\"\n"
        "Reply: \"That was too slow, full stop — we've since moved to a 24-hour first-response guarantee. "
        "Your ticket is now flagged priority. Is the original issue still open?\"\n\n"
        "Feedback: \"app logs me out every hour on mobile, super annoying, thinking of cancelling\"\n"
        "Reply:"
    ))
    note("no instructions about tone were given — the EXAMPLES carried the style, structure, and length.")


# ═══ STAGE 6 · your task, the four moves ══════════════════════════════════════
def stage_yours():
    from tutor import TTY_IN
    if not TTY_IN:
        note("non-interactive run — skipping the build-your-own finale.")
        return
    say("""
        Now yours. Think of one real task from your job you'd hand an assistant.
        We'll build the prompt move by move — press Enter to skip any move.
    """)
    try:
        task = input(f"  {yellow('the task ›')} ").strip()
        if not task:
            note("no task — skipping.")
            return
        role = input(f"  {yellow('Role — who should it be? ›')} ").strip()
        goal = input(f"  {yellow('Goal — what does done look like? ›')} ").strip()
        ctx = input(f"  {yellow('Context — constraints only you know ›')} ").strip()
        tmpl = input(f"  {yellow('Template — the shape you want back ›')} ").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return
    parts = []
    if role: parts.append(f"You are {role}.")
    if goal: parts.append(f"Goal: {goal}")
    if ctx:  parts.append(f"Context: {ctx}")
    if tmpl: parts.append(f"Answer in exactly this template:\n{tmpl}")
    prompt = "\n".join(parts + ["", task])
    panel("your assembled prompt", prompt)
    run_prompt("your prompt, answered", prompt)
    say("Save that prompt somewhere permanent — it's the first tool in your operator toolbox.")


# ═══ the lab ══════════════════════════════════════════════════════════════════
LAB = Tutor(
    title="Lab 2 · Prompt Patterns That Work",
    tagline="Modern AI Pro · AI Operator · Role · Goal · Context · Template, one move at a time",
    mission="""
        One realistic task — summarizing messy customer feedback — taken from
        vague to dependable by adding the four moves one at a time. You'll watch
        the SAME model get sharper at every stage without changing a single
        model setting. Then few-shot, and finally the same four moves on a task
        from your own job.
    """,
    stages=[
        Stage("The vague ask",             "What everyone types on day one — and why it disappoints.", stage_vague, "1"),
        Stage("Role + Goal",               "Who to be, what done looks like. Watch triage appear.", stage_role_goal, "1"),
        Stage("Context",                   "The constraints only you know — the biggest single jump.", stage_context, "1"),
        Stage("Template",                  "The exact shape back. The prompt becomes reusable software.", stage_template, "1"),
        Stage("Few-shot",                  "Teach by example — tone and style ride along free.", stage_fewshot, "1"),
        Stage("Your task, the four moves", "Build an R·G·C·T prompt for YOUR real work, interactively.", stage_yours, "1"),
    ],
    outro="""
        Shipped: the four moves, felt one at a time — and a prompt of your own.
        Next, Lab 3: structured outputs — the Template move graduates to JSON
        that machines (and spreadsheets) can read.
    """,
)

if __name__ == "__main__":
    LAB.run(provider_line=f"provider: Modern AI Pro class proxy · {modernai.BASE_URL}")
