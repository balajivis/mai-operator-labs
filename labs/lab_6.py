# -*- coding: utf-8 -*-
"""Lab 6 — Project II · Real-time News Agent (interactive CLI tutor)

Modern AI Pro · AI Operator (Level 1) · the second promised portfolio project

Run it as a guided walkthrough:   python labs/lab_6.py

The mission: the model's knowledge STOPS at its training date — so give it a
TOOL. You'll watch the full function-calling loop in the open: the model asks
for a web search, your Python runs it, the model reads the results and answers
with today's news — then adds sentiment and a so-what per story. This is the
pattern under every AI agent you've ever seen.
"""

# ── path shim ─────────────────────────────────────────────────────────────────
import json
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

_here = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_here.parent / "practice"))

import modernai
from tutor import Tutor, Stage, Spinner, say, note, panel, yellow, green

# ── the raw model call — what modernai.complete() does, PLUS tools ────────────
def llm(messages, tools=None):
    """One chat-completions call, returning the full message (not just text) —
    because a tool-using model may answer with a TOOL REQUEST instead of words."""
    body = {"messages": messages, "max_tokens": 900}
    if tools:
        body["tools"] = tools
    req = urllib.request.Request(
        modernai.BASE_URL + "/chat/completions", method="POST",
        headers={"Authorization": f"Bearer {modernai._get_key()}",
                 "Content-Type": "application/json", "User-Agent": modernai._UA},
        data=json.dumps(body).encode())
    for attempt in (1, 2):                 # one polite retry on a gateway blip
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.loads(r.read().decode())["choices"][0]["message"]
        except urllib.error.HTTPError as e:
            if e.code >= 500 and attempt == 1:
                time.sleep(2)
                continue
            raise


# ── THE TOOL: live news search (Hacker News archive — no key needed) ──────────
def fetch_news(topic: str, limit: int = 5) -> list:
    """Search live tech-news headlines. Returns [{title, url, points, age}]."""
    q = urllib.parse.urlencode({"query": topic, "tags": "story", "hitsPerPage": limit})
    with urllib.request.urlopen(f"https://hn.algolia.com/api/v1/search_by_date?{q}", timeout=30) as r:
        hits = json.loads(r.read().decode())["hits"]
    return [{"title": h.get("title") or "(untitled)",
             "url": h.get("url") or f"https://news.ycombinator.com/item?id={h['objectID']}",
             "points": h.get("points") or 0,
             "posted": (h.get("created_at") or "")[:10]}
            for h in hits]

# How we DESCRIBE the tool to the model — the schema IS the interface.
NEWS_TOOL = [{
    "type": "function",
    "function": {
        "name": "fetch_news",
        # The index matches EVERY word sent, so a long phrase with a date in it returns
        # nothing. Saying so here is what keeps the model's searches short — try cutting the
        # description back to its first two sentences and watch stage 3 come back thin.
        "description": ("Search live tech news headlines, newest first. Use for anything after your training cutoff. "
                        "The index matches EVERY word you send, so keep each search to 1-3 keywords: no dates, "
                        "and no filler like 'news' or 'this week'. For a broad question, run a few short "
                        "searches rather than one long one."),
        "parameters": {
            "type": "object",
            "properties": {"topic": {"type": "string", "description": "1-3 keywords, e.g. 'AI agents' or 'open source LLM'"}},
            "required": ["topic"],
        },
    },
}]

QUESTION = "What's happening with AI agents this week? Cite the stories you used."


# ═══ STAGE 1 · the model is frozen in time ════════════════════════════════════
def stage_frozen():
    say("First, the honest failure: ask about THIS WEEK with no tools at all.")
    with Spinner("asking (no tools)"):
        msg = llm([{"role": "user", "content": QUESTION}])
    panel("no tools — the model alone", (msg.get("content") or "")[:900])
    say("""
        Whatever it said, it CANNOT actually know — its training data ended months
        ago. Models either admit that (good) or improvise around it (dangerous).
        Every "AI with live data" you've seen fixes this the same way: a tool.
    """)


# ═══ STAGE 2 · the tool, run by hand ══════════════════════════════════════════
def stage_tool():
    say("""
        Here's the tool — ten lines in this file called fetch_news(): a plain web
        request to a live news index. No AI anywhere. Run it yourself first so
        there's no mystery about what the model will be given:
    """)
    with Spinner("fetch_news('AI agents')"):
        stories = fetch_news("AI agents")
    panel("live headlines, raw", "\n".join(f"· [{s['posted']}] {s['title']}  ({s['points']} pts)" for s in stories))
    note("a tool is just a FUNCTION. The 'agent' part is letting the model decide when to call it.")


# ═══ STAGE 3 · function calling — the full loop, in the open ══════════════════
def stage_loop():
    say("""
        Now the handshake, step by step. We send the SAME question plus the tool's
        schema. Watch what comes back — not an answer, a REQUEST:
    """)
    messages = [{"role": "user", "content": QUESTION}]
    with Spinner("round 1 — model decides"):
        msg = llm(messages, tools=NEWS_TOOL)
    calls = msg.get("tool_calls") or []
    if not calls:
        panel("unexpected — it answered directly", (msg.get("content") or "")[:400])
        note("models occasionally skip the tool; run this stage again (r).")
        return
    panel("the model's TOOL REQUEST (verbatim)", json.dumps(
        [{"function": c["function"]["name"], "arguments": json.loads(c["function"]["arguments"])} for c in calls],
        indent=2))
    if len(calls) > 1:
        note(f"it fanned out — {len(calls)} searches AT ONCE (parallel tool calls). The rule:")
        note("EVERY tool_call_id must get a tool response, or the API rejects the whole chat.")
    say("The model chose the search phrases itself. Now YOUR code runs the tool — once per request — and hands every result back:")
    messages.append(msg)
    for c in calls:
        topic = json.loads(c["function"]["arguments"]).get("topic", "AI")
        with Spinner(f"running fetch_news({topic!r})"):
            result = fetch_news(topic)
        messages.append({"role": "tool", "tool_call_id": c["id"], "content": json.dumps(result)})
    with Spinner("next round — model reads the results"):
        final = llm(messages, tools=NEWS_TOOL)
    # Real agents sometimes ask AGAIN (a sharper query) before answering —
    # follow the loop until it speaks, capped so it can never spin forever.
    hops = 1
    while (final.get("tool_calls") or []) and hops < 3:
        note(f"round {hops + 1}: {len(final['tool_calls'])} more search(es) requested")
        messages.append(final)
        for c in final["tool_calls"]:
            topic = json.loads(c["function"]["arguments"]).get("topic", "AI")
            messages.append({"role": "tool", "tool_call_id": c["id"], "content": json.dumps(fetch_news(topic))})
        with Spinner(f"round {hops + 2} — answering"):
            final = llm(messages, tools=NEWS_TOOL)
        hops += 1
    panel("grounded answer", (final.get("content") or "(no text — run again)")[:1200])
    say("""
        That's function calling end-to-end: model requests (sometimes several at
        once) → your code answers EVERY request id → model reads → answers with
        citations it could never have invented. The model never touched the
        internet; YOUR ten-line function did.
    """)


# ═══ STAGE 4 · sentiment + so-what — the briefing ═════════════════════════════
def stage_briefing():
    say("""
        A pile of headlines isn't a briefing. Lab 3's trick — schema-constrained
        JSON — turns each story into sentiment + a one-line "so what":
    """)
    with Spinner("fetching fresh stories"):
        stories = fetch_news("artificial intelligence", limit=4)
    schema = ('For each story return JSON: {"stories":[{"title": str, '
              '"sentiment": "positive"|"negative"|"neutral", "so_what": "one sentence for a busy exec"}]} '
              "No markdown fences.")
    with Spinner("analyzing all 4 in one call"):
        raw = llm([{"role": "user", "content": schema + "\n\nStories:\n" + json.dumps(stories)}])
    data = json.loads((raw.get("content") or "").strip().strip("`").removeprefix("json"))
    lines = [f"{ {'positive':'▲','negative':'▼','neutral':'·'}[s['sentiment']] } {s['title'][:58]:<58} {s['so_what']}"
             for s in data["stories"]]
    panel("your news briefing", "\n".join(lines))
    note("fetch → analyze → brief: Project II's whole shape. The syllabus calls this 'actionable insights'.")


# ═══ STAGE 5 · your topic ═════════════════════════════════════════════════════
def stage_yours():
    from tutor import TTY_IN
    if not TTY_IN:
        note("non-interactive run — skipping free play.")
        return
    say("Your agent now. Give it any topic — your industry, a company, a technology. Empty line quits.")
    while True:
        try:
            topic = input(f"  {yellow('topic ›')} ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not topic:
            break
        messages = [{"role": "user", "content":
                     f"Brief me on recent news about: {topic}. Use the tool, then give 3 bullets with a citation each."}]
        with Spinner("agent working"):
            msg = llm(messages, tools=NEWS_TOOL)
            hops = 0
            while (msg.get("tool_calls") or []) and hops < 3:      # the agent loop, capped
                messages.append(msg)
                for call in msg["tool_calls"]:                      # answer EVERY parallel call
                    result = fetch_news(json.loads(call["function"]["arguments"]).get("topic", topic))
                    messages.append({"role": "tool", "tool_call_id": call["id"], "content": json.dumps(result)})
                msg = llm(messages, tools=NEWS_TOOL)
                hops += 1
        print(f"\n  {green('agent ›')} {(msg.get('content') or '(no answer)')}\n")


# ═══ the lab ══════════════════════════════════════════════════════════════════
LAB = Tutor(
    title="Lab 6 · Project II — Real-time News Agent",
    tagline="Modern AI Pro · AI Operator · tool use & function calling, end to end",
    mission="""
        The model's knowledge has an expiry date; your tools don't. Today you
        hand the model a ten-line web-search function, watch it ASK to use it,
        run it on the model's behalf, and get back a cited, current answer —
        then add sentiment and a so-what per story. When you see "agent" in the
        wild, this loop is what's inside.
    """,
    stages=[
        Stage("The model is frozen in time",  "Ask about this week with no tools — watch it fail honestly (or not).", stage_frozen, "1"),
        Stage("The tool, run by hand",        "fetch_news() is ten keyless lines. No AI, no mystery.", stage_tool, "0"),
        Stage("Function calling — the loop",  "Model requests → your code runs it → model answers with citations.", stage_loop, "2"),
        Stage("Sentiment + so-what",          "Lab 3's schema trick turns headlines into an exec briefing.", stage_briefing, "1"),
        Stage("Your topic",                   "A capped agent loop researches anything you type.", stage_yours, "n"),
    ],
    outro="""
        Shipped: Project II — a working news agent whose every moving part you
        wrote or read. The tool schema, the request/execute/answer loop, and the
        briefing format go straight into your portfolio. Next: Lab 7 — semantic
        search, where meaning replaces keywords.
    """,
)

if __name__ == "__main__":
    LAB.run(provider_line=f"provider: Modern AI Pro class proxy · {modernai.BASE_URL}")
