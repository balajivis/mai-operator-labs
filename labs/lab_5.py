# -*- coding: utf-8 -*-
"""Lab 5 — Project I · Production Chatbot (interactive CLI tutor)

Modern AI Pro · AI Operator (Level 1) · the first promised portfolio project

Run it as a guided walkthrough:   python labs/lab_5.py
  · each STAGE explains itself, waits for you (Enter), runs, then shows status
  · Enter = run · s = skip · q = quit

The mission: build the syllabus's Project I for real — a chatbot with
persistent memory, conversation history, and context-window management —
in five small steps, each one visible. The finale wraps YOUR function in a
real browser chat UI (Gradio, the lab's one optional install).
"""

# ── path shim: the lab lives in labs/, the client kit lives in practice/ ──────
import json
import pathlib
import sys

_here = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_here.parent / "practice"))

import modernai
from tutor import Tutor, Stage, Spinner, say, note, panel, yellow, green

MEMORY_FILE = _here / "chat_memory.json"   # stage 4 writes it; delete to reset

# ── the chatbot, grown stage by stage ─────────────────────────────────────────
history: list = []                         # [{"role": "user"|"assistant", "content": ...}]
SYSTEM = {"role": "system", "content": "You are a helpful assistant. Be concise."}

def reply(user_msg: str) -> str:
    """THE chatbot function — every stage upgrades what surrounds this call."""
    history.append({"role": "user", "content": user_msg})
    answer = modernai.complete([SYSTEM] + trimmed(history))
    history.append({"role": "assistant", "content": answer})
    return answer

def trimmed(msgs: list, budget_chars: int = 8000) -> list:
    """Context-window management: keep the newest turns that fit the budget.
    (Real apps count tokens; characters are the honest beginner proxy — ~4 chars/token.)"""
    kept, used = [], 0
    for m in reversed(msgs):
        used += len(m["content"])
        if used > budget_chars:
            break
        kept.append(m)
    return list(reversed(kept))


# ═══ STAGE 1 · a chatbot with amnesia ═════════════════════════════════════════
def stage_amnesia():
    say("First, the broken version — each question sent ALONE, no history at all.")
    q1, q2 = "My name is Priya and I run a bakery in Austin.", "What kind of business do I run?"
    with Spinner("turn 1"):
        a1 = modernai.complete(q1)
    panel("turn 1", f"you › {q1}\nbot › {a1}")
    with Spinner("turn 2 — sent with NO history"):
        a2 = modernai.complete(q2)
    panel("turn 2", f"you › {q2}\nbot › {a2}")
    note("it has no idea — every complete() call starts from a blank slate.")
    say("""
        LLMs are STATELESS. The API remembers nothing between calls; any "memory"
        a chatbot seems to have is memory YOU send back with every request. That
        one fact explains half of chatbot engineering.
    """)


# ═══ STAGE 2 · history — the fix ══════════════════════════════════════════════
def stage_history():
    history.clear()
    q1, q2 = "My name is Priya and I run a bakery in Austin.", "What kind of business do I run?"
    with Spinner("turn 1"):
        a1 = reply(q1)
    with Spinner("turn 2 — history included this time"):
        a2 = reply(q2)
    panel("the same two turns, with history", f"you › {q1}\nbot › {a1}\n\nyou › {q2}\nbot › {a2}")
    note("same model, same questions — the only change is sending the conversation so far.")
    say("""
        The whole trick is a LIST. Each turn appends {role, content} and sends the
        list back. That list IS the conversation — and `reply()` in this file is
        now a real multi-turn chatbot in eight lines. Read it.
    """)


# ═══ STAGE 3 · the context window — why you must trim ═════════════════════════
def stage_window():
    say("""
        History grows every turn, but models accept a FINITE context window — and
        you pay per token for everything you send. Production chatbots trim.
        Watch `trimmed()` protect the budget on an artificially huge history:
    """)
    fake = [{"role": "user", "content": f"(old message {i}) " + "blah " * 200} for i in range(30)]
    fake.append({"role": "user", "content": "the newest, most relevant message"})
    kept = trimmed(fake)
    panel("trimming in action", (
        f"turns in history : {len(fake)}  (~{sum(len(m['content']) for m in fake):,} chars)\n"
        f"turns sent       : {len(kept)}  (~{sum(len(m['content']) for m in kept):,} chars — inside the 8,000-char budget)\n"
        f"newest kept?     : {'YES' if kept[-1]['content'] == fake[-1]['content'] else 'no'}"
    ))
    note("newest-first, oldest dropped — recency wins. Smarter variants (summarize the old")
    note("part instead of dropping it) are an L2 topic; the budget discipline is L1.")


# ═══ STAGE 4 · persistent memory — survive a restart ══════════════════════════
def stage_persist():
    MEMORY_FILE.write_text(json.dumps(history, indent=2))
    say(f"""
        One line — json.dump — and the conversation now lives on disk at
        {MEMORY_FILE.name}. Loading it back on startup is the entire difference
        between a demo and a product: close the lab, run it tomorrow, and Priya's
        bakery is still in memory.
    """)
    restored = json.loads(MEMORY_FILE.read_text())
    with Spinner("proving it — fresh process asks from the FILE, not RAM"):
        answer = modernai.complete([SYSTEM] + restored + [{"role": "user", "content": "Remind me: what's my name and city?"}])
    panel("after reload from disk", f"bot › {answer}")
    note("real products swap the JSON file for a database row per user — same idea, same shape.")


# ═══ STAGE 5 · persona — give it a job ════════════════════════════════════════
def stage_persona():
    SYSTEM["content"] = ("You are the front-desk assistant for Priya's Bakery in Austin. "
                         "Warm, brief, always end by offering one concrete next step. "
                         "If asked something unrelated to the bakery, politely steer back.")
    with Spinner("same chatbot, new job"):
        a = reply("Do you do custom birthday cakes?")
    panel("the persona at work", f"you › Do you do custom birthday cakes?\nbot › {a}")
    say("""
        The system prompt is the chatbot's JOB DESCRIPTION — tone, scope, guardrails
        — and it rides along on every call, immune to trimming (notice `reply()`
        always sends it first). Changing that one string re-deploys your bot as a
        different product. This is where your Lab 2 prompt patterns plug in.
    """)


# ═══ STAGE 6 · the browser UI (Gradio finale) ═════════════════════════════════
def stage_gradio():
    try:
        import gradio as gr  # noqa: F401
    except ImportError:
        panel("one install, then rerun this stage", (
            "pip install gradio\n"
            "python labs/lab_5.py     # Enter through to stage 6"
        ))
        note("gradio is this lab's ONE optional dependency — everything else was stdlib.")
        return
    from tutor import TTY_IN
    if not TTY_IN:
        note("non-interactive run — not launching a browser UI.")
        return
    say("""
        Launching now. Your `reply()` function — history, trimming, persistence,
        persona and all — is about to open in a real chat UI in your browser.
        Screenshot it: this is Project I of your portfolio. Ctrl+C here ends it.
    """)
    import gradio as gr

    def ui_chat(message, ui_history):
        return reply(message)

    gr.ChatInterface(
        ui_chat,
        title="Priya's Bakery — Production Chatbot",
        description="Modern AI Pro · AI Operator · Project I (history · trimming · persistence · persona)",
        theme=gr.themes.Monochrome(),
    ).launch(inbrowser=True)


# ═══ the lab ══════════════════════════════════════════════════════════════════
LAB = Tutor(
    title="Lab 5 · Project I — Production Chatbot",
    tagline="Modern AI Pro · AI Operator · memory, history, context management — then a real UI",
    mission="""
        The syllabus promised it; today you build it. One function — reply() —
        grows through five production concerns: statelessness, history, the
        context window, persistence, persona. Then Gradio wraps that same
        function in a browser chat you can screenshot for your portfolio.
    """,
    stages=[
        Stage("A chatbot with amnesia",       "See statelessness with your own eyes — the bot forgets turn 1 by turn 2.", stage_amnesia, "2"),
        Stage("History — the fix",            "Send the conversation back each turn. Eight lines → multi-turn chat.", stage_history, "2"),
        Stage("The context window",           "History grows forever; budgets don't. Trim newest-first, visibly.", stage_window, "0"),
        Stage("Persistent memory",            "json.dump the conversation; reload proves it survives a restart.", stage_persist, "1"),
        Stage("Persona — give it a job",      "The system prompt as job description; one string re-deploys the bot.", stage_persona, "1"),
        Stage("The browser UI",               "pip install gradio → your reply() opens as a real chat app.", stage_gradio, "n"),
    ],
    outro="""
        Shipped: Project I. A chatbot with real memory management — and you can
        read every line of it. Delete chat_memory.json to reset. Next in the
        project run: the Real-time News Agent (tool use begins).
    """,
)

if __name__ == "__main__":
    LAB.run(provider_line=f"provider: Modern AI Pro class proxy · {modernai.BASE_URL}")
