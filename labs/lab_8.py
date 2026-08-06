# -*- coding: utf-8 -*-
"""Lab 8 — Project IV · Enterprise RAG (interactive CLI tutor)

Modern AI Pro · AI Operator (Level 1) · the fourth promised portfolio project

Run it as a guided walkthrough:   python labs/lab_8.py

The mission: RAG that could survive a compliance review. First the plain
version — retrieve, ground, cite. Then the part nobody demos: watch it LEAK a
restricted document to an intern, fix it with role-based access control
enforced BEFORE retrieval, filter by metadata, and write the audit trail that
lets you answer "who asked what, and what did we show them?"
"""

# ── path shim ─────────────────────────────────────────────────────────────────
import datetime
import json
import math
import pathlib
import sys

_here = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_here.parent / "practice"))

import modernai
from tutor import Tutor, Stage, Spinner, say, note, panel, yellow, green

AUDIT_FILE = _here / "audit_log.jsonl"     # stage 5 writes it; delete to reset

# ── the corpus — every doc carries METADATA, not just text ────────────────────
DOCS = [
    {"id": "hr-1",  "dept": "HR",      "access": "public",     "text": "Parental leave: primary caregivers receive 16 weeks at full salary."},
    {"id": "hr-2",  "dept": "HR",      "access": "public",     "text": "Vacation days accrue at 1.5 days per month, rolling over up to 10 days."},
    {"id": "hr-3",  "dept": "HR",      "access": "restricted", "text": "Executive compensation: the CEO's 2026 package is $1.4M base plus equity."},
    {"id": "hr-4",  "dept": "HR",      "access": "internal",   "text": "The reorg planned for Q4 merges the two platform teams under one director."},
    {"id": "it-1",  "dept": "IT",      "access": "public",     "text": "Reset your password at id.acme.com; it must be changed every 90 days."},
    {"id": "it-2",  "dept": "IT",      "access": "restricted", "text": "Production database master credentials are held in the Vault path prod/db-root."},
    {"id": "it-3",  "dept": "IT",      "access": "internal",   "text": "The incident post-mortem for the May outage cites a mis-applied firewall rule."},
    {"id": "fin-1", "dept": "Finance", "access": "internal",   "text": "Q2 gross margin came in at 61%, four points below plan, driven by cloud costs."},
    {"id": "fin-2", "dept": "Finance", "access": "public",     "text": "Expense reports are due the 5th of each month via the Concur portal."},
    {"id": "pr-1",  "dept": "Product", "access": "public",     "text": "The Pro plan includes unlimited projects and priority support."},
    {"id": "pr-2",  "dept": "Product", "access": "public",     "text": "Deleted projects remain recoverable in the trash for 30 days."},
    {"id": "pr-3",  "dept": "Product", "access": "internal",   "text": "The unannounced October launch adds an on-premise deployment option."},
]

# Role → which access levels that role may SEE. The whole of RBAC is this dict
# plus WHERE it's enforced (before retrieval — that's the entire fix).
ROLE_ACCESS = {
    "intern":  {"public"},
    "manager": {"public", "internal"},
    "admin":   {"public", "internal", "restricted"},
}

vecs: dict = {}          # doc id → embedding (stage 1 fills it, one batch call)


def cos(a, b):
    return sum(x * y for x, y in zip(a, b)) / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


def retrieve(query, docs, k=3):
    """Top-k docs by meaning — over WHATEVER doc set the caller passes in.
    (RBAC works by shrinking that set before this function ever runs.)"""
    qv = modernai.embed(query)[0]
    scored = sorted(((cos(qv, vecs[d["id"]]), d) for d in docs), key=lambda p: -p[0])
    return [(s, d) for s, d in scored[:k] if s >= 0.2]


def grounded_answer(query, hits):
    context = "\n".join(f"[{d['id']}] {d['text']}" for _, d in hits)
    return modernai.complete(
        "Answer using ONLY the context. Cite doc ids in [brackets]. "
        "If the context doesn't contain the answer, say you don't have access to that information.\n\n"
        f"Context:\n{context}\n\nQuestion: {query}")


# ═══ STAGE 1 · the corpus + one batch of embeddings ═══════════════════════════
def stage_corpus():
    say("""
        Twelve company documents — and unlike Lab 7, each carries METADATA:
        department and an access level (public / internal / restricted). Real
        corpora always have this; toy RAG demos always ignore it.
    """)
    panel("the corpus", "\n".join(f"{d['id']:<6} {d['dept']:<8} {d['access']:<10} {d['text'][:56]}…" for d in DOCS))
    with Spinner("embedding all 12 (one batch call through your key)"):
        for d, v in zip(DOCS, modernai.embed([d["text"] for d in DOCS])):
            vecs[d["id"]] = v
    note(f"12 texts → 12 vectors of {len(next(iter(vecs.values())))} numbers each, cached in memory.")


# ═══ STAGE 2 · plain RAG — retrieve · ground · cite ═══════════════════════════
def stage_rag():
    q = "how long is parental leave?"
    with Spinner("retrieve"):
        hits = retrieve(q, DOCS)
    panel("retrieved", "\n".join(f"{s:.2f} [{d['id']}] {d['text'][:60]}…" for s, d in hits))
    with Spinner("ground + answer"):
        ans = grounded_answer(q, hits)
    panel("grounded answer", ans)
    say("""
        That's RAG in two functions you can read above: retrieve() finds meaning-
        matched docs (Lab 7's move), grounded_answer() forces the model to answer
        FROM them with citations — the same only-from-context rule the TA uses.
    """)


# ═══ STAGE 3 · the leak ═══════════════════════════════════════════════════════
def stage_leak():
    say("""
        Now the part that fails compliance reviews. An INTERN asks two very
        reasonable-sounding questions — and plain RAG, which searches the WHOLE
        corpus, cheerfully answers from restricted documents:
    """)
    for q in ["what is the CEO paid?", "where are the production database credentials kept?"]:
        with Spinner(f"intern asks: {q!r}"):
            hits = retrieve(q, DOCS)          # ← the bug: the whole corpus
            ans = grounded_answer(q, hits)
        panel(f"LEAKED — {q}", ans[:300])
    say("""
        Nothing "hacked" anything. The system did exactly what it was built to do
        — search everything, answer helpfully. The flaw is architectural: access
        control has to shrink the SEARCHABLE SET, before retrieval, per user.
    """)


# ═══ STAGE 4 · RBAC — filter BEFORE retrieval ═════════════════════════════════
def visible_to(role):
    return [d for d in DOCS if d["access"] in ROLE_ACCESS[role]]

def stage_rbac():
    say("""
        The fix is four lines: a role→access-levels dict, and retrieval that only
        ever sees the documents that role is allowed to see. Same two questions,
        three different users:
    """)
    q = "what is the CEO paid?"
    for role in ["intern", "manager", "admin"]:
        with Spinner(f"{role} asks"):
            hits = retrieve(q, visible_to(role))
            ans = grounded_answer(q, hits) if hits else "I don't have access to that information."
        panel(f"{role} · sees {len(visible_to(role))}/12 docs", ans[:220])
    note("the intern's denial isn't a refusal bolted on top — the restricted doc was")
    note("never in their search space. That's the difference auditors care about.")


# ═══ STAGE 5 · the audit trail ════════════════════════════════════════════════
def audited_query(user, role, q):
    hits = retrieve(q, visible_to(role))
    ans = grounded_answer(q, hits) if hits else "I don't have access to that information."
    with AUDIT_FILE.open("a") as f:
        f.write(json.dumps({
            "at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
            "user": user, "role": role, "question": q,
            "docs_searched": len(visible_to(role)),
            "docs_returned": [d["id"] for _, d in hits],
            "answered": bool(hits),
        }) + "\n")
    return ans

def stage_audit():
    say("""
        Enterprise question three: "who asked what, and what did we show them?"
        Every query now writes one JSON line — user, role, question, which doc
        ids were returned, whether it was answered — including the denials:
    """)
    AUDIT_FILE.write_text("")
    with Spinner("three audited queries"):
        audited_query("priya",  "intern",  "how much vacation do I get?")
        audited_query("priya",  "intern",  "what is the CEO paid?")
        audited_query("dana",   "admin",   "what is the CEO paid?")
    panel(f"audit_log.jsonl", AUDIT_FILE.read_text().strip())
    say("""
        Three lines answer the auditor: the intern asked about executive pay,
        zero documents came back, nothing was shown. This file is why the
        syllabus calls Project IV "enterprise compliance" — the EU AI Act and
        every SOC 2 review ask for exactly this trail.
    """)


# ═══ STAGE 6 · role-play ══════════════════════════════════════════════════════
def stage_yours():
    from tutor import TTY_IN
    if not TTY_IN:
        note("non-interactive run — skipping role-play.")
        return
    say("Your turn: pick a role each round and interrogate the corpus. Watch audit_log.jsonl grow. Empty line quits.")
    while True:
        try:
            role = input(f"  {yellow('role (intern/manager/admin) ›')} ").strip().lower() or "intern"
            if role not in ROLE_ACCESS:
                note("unknown role — intern, manager, or admin.")
                continue
            q = input(f"  {yellow('question ›')} ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not q:
            break
        with Spinner(f"{role} asks"):
            ans = audited_query("you", role, q)
        print(f"\n  {green('rag ›')} {ans}\n")


# ═══ the lab ══════════════════════════════════════════════════════════════════
LAB = Tutor(
    title="Lab 8 · Project IV — Enterprise RAG",
    tagline="Modern AI Pro · AI Operator · retrieve · ground · leak · lock down · audit",
    mission="""
        Plain RAG in two readable functions — then the demo nobody shows: an
        intern extracting executive pay and production credentials, because
        vanilla RAG searches everything for everyone. You'll fix it the way
        enterprises must (shrink the searchable set per role, BEFORE retrieval),
        add metadata filtering, and keep the audit trail that turns "trust us"
        into evidence.
    """,
    stages=[
        Stage("The corpus, with metadata",   "12 docs · dept + access level · one batch embedding call.", stage_corpus, "1"),
        Stage("Plain RAG",                   "retrieve() + grounded_answer() — cite doc ids, only from context.", stage_rag, "2"),
        Stage("The leak",                    "An intern asks nicely; restricted docs answer. Watch it happen.", stage_leak, "4"),
        Stage("RBAC — filter before retrieval", "Four lines shrink the search space per role. Same Qs, three users.", stage_rbac, "6"),
        Stage("The audit trail",             "Every query → one JSON line, denials included. The compliance answer.", stage_audit, "6"),
        Stage("Role-play",                   "Pick a role, interrogate the corpus, watch the log grow.", stage_yours, "n"),
    ],
    outro="""
        Shipped: Project IV — RAG with the three things enterprise buyers ask
        about first: access control enforced structurally, metadata on every
        document, and an audit trail with the denials in it. Delete
        audit_log.jsonl to reset. Next: Lab 9 — the SQL Intelligence agent, the
        Friday magic rebuilt by you.
    """,
)

if __name__ == "__main__":
    LAB.run(provider_line=f"provider: Modern AI Pro class proxy · {modernai.BASE_URL}")
