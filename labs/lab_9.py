# -*- coding: utf-8 -*-
"""Lab 9 — Project V · SQL Intelligence (interactive CLI tutor)

Modern AI Pro · AI Operator (Level 1) · the fifth promised portfolio project

Run it as a guided walkthrough:   python labs/lab_9.py

The mission: Friday's opening demo — querying a database in plain English —
rebuilt by you, every part visible. Seed a real SQLite database, hand the
model the SCHEMA (that's the whole trick), watch it write SQL, execute it,
and compose the answer. Then the part the demo skipped: what happens when
someone asks it to delete the data — and the two-layer guard that makes the
answer "nothing".
"""

# ── path shim ─────────────────────────────────────────────────────────────────
import json
import pathlib
import sqlite3
import sys

_here = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_here.parent / "practice"))

import modernai
from tutor import Tutor, Stage, Spinner, say, note, panel, yellow, green

DB = _here / "acme.db"                     # seeded by stage 1; delete to reset


# ── the database — small, real, deterministic ─────────────────────────────────
def seed_db():
    con = sqlite3.connect(DB)
    cur = con.cursor()
    cur.executescript("""
        DROP TABLE IF EXISTS employees; DROP TABLE IF EXISTS customers;
        DROP TABLE IF EXISTS products;  DROP TABLE IF EXISTS orders;
        CREATE TABLE employees (id INTEGER PRIMARY KEY, name TEXT, dept TEXT, salary INTEGER, hire_year INTEGER);
        CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT, city TEXT, segment TEXT);
        CREATE TABLE products  (id INTEGER PRIMARY KEY, name TEXT, category TEXT, unit_price REAL);
        CREATE TABLE orders    (id INTEGER PRIMARY KEY, customer_id INTEGER REFERENCES customers(id),
                                product_id INTEGER REFERENCES products(id),
                                quantity INTEGER, order_date TEXT);
    """)
    cur.executemany("INSERT INTO employees VALUES (?,?,?,?,?)", [
        (1, "Priya Sharma", "Engineering", 148000, 2021), (2, "Dana Wu", "Engineering", 139000, 2022),
        (3, "Marcus Cole", "Engineering", 121000, 2024),  (4, "Aisha Khan", "Sales", 96000, 2020),
        (5, "Tom Brady", "Sales", 88000, 2023),           (6, "Elena Petrova", "Sales", 104000, 2019),
        (7, "Ravi Iyer", "Support", 72000, 2022),         (8, "Sofia Reyes", "Support", 69000, 2024),
        (9, "Jack Ma", "Finance", 118000, 2018),          (10, "Nina Patel", "Finance", 111000, 2021),
    ])
    cur.executemany("INSERT INTO customers VALUES (?,?,?,?)", [
        (1, "Globex", "Chicago", "enterprise"), (2, "Initech", "Austin", "startup"),
        (3, "Umbrella", "Boston", "enterprise"), (4, "Hooli", "Palo Alto", "startup"),
        (5, "Stark Industries", "New York", "enterprise"), (6, "Pied Piper", "Palo Alto", "startup"),
    ])
    cur.executemany("INSERT INTO products VALUES (?,?,?,?)", [
        (1, "Core License", "software", 1200.0), (2, "Pro License", "software", 3600.0),
        (3, "Onboarding Pack", "services", 2500.0), (4, "Priority Support", "services", 900.0),
        (5, "API Add-on", "software", 750.0),
    ])
    cur.executemany("INSERT INTO orders VALUES (?,?,?,?,?)", [
        (1, 1, 2, 4, "2026-05-14"), (2, 1, 4, 4, "2026-05-14"), (3, 2, 1, 2, "2026-05-28"),
        (4, 3, 2, 6, "2026-06-02"), (5, 3, 3, 1, "2026-06-02"), (6, 4, 1, 3, "2026-06-19"),
        (7, 5, 2, 10, "2026-06-30"), (8, 5, 4, 10, "2026-07-01"), (9, 6, 5, 8, "2026-07-11"),
        (10, 2, 5, 1, "2026-07-15"), (11, 4, 3, 1, "2026-07-22"), (12, 5, 5, 12, "2026-07-29"),
    ])
    con.commit()
    con.close()


def get_schema() -> str:
    """The whole trick: the CREATE statements ARE the model's map of the data."""
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    rows = con.execute("SELECT sql FROM sqlite_master WHERE type='table' AND sql IS NOT NULL").fetchall()
    con.close()
    return "\n".join(r[0] for r in rows)


def generate_sql(question: str) -> str:
    raw = modernai.complete(
        "You translate questions into a single SQLite SELECT statement.\n"
        f"Schema:\n{get_schema()}\n\n"
        "Rules: one SELECT only — never modify data. Use only tables/columns from the schema. "
        "If the question cannot be answered from this schema, return exactly: CANNOT_ANSWER.\n"
        "Return ONLY the SQL, no markdown fences, no commentary.\n\n"
        f"Question: {question}")
    return raw.strip().strip("`").removeprefix("sql").strip()


def run_readonly(sql: str):
    """Layer 2 of the guard: the CONNECTION is read-only. Even if a write
    slips past every check, SQLite itself refuses it."""
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        rows = [dict(r) for r in con.execute(sql).fetchall()]
    finally:
        con.close()
    return rows


def sql_answer(question: str):
    """The full pipeline — returns (sql, rows, answer)."""
    sql = generate_sql(question)
    if sql == "CANNOT_ANSWER" or not sql.lower().lstrip("( ").startswith("select"):   # layer 1: structural check
        return sql, None, "I can only run read-only SELECT queries that this schema can answer."
    rows = run_readonly(sql)
    answer = modernai.complete(
        f"Question: {question}\nSQL used: {sql}\nRows (JSON): {json.dumps(rows[:40])}\n\n"
        "Answer the question in one or two plain-English sentences using ONLY these rows. "
        "Include the key numbers.")
    return sql, rows, answer


# ═══ STAGE 1 · a real database ════════════════════════════════════════════════
def stage_db():
    seed_db()
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    counts = {t: con.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
              for t in ["employees", "customers", "products", "orders"]}
    con.close()
    panel("acme.db (seeded)", "\n".join(f"{t:<10} {n} rows" for t, n in counts.items()))
    say("""
        A real four-table company database — employees, customers, products,
        orders — created by the plain SQL at the top of this file. On Friday you
        watched a database answer English; the rest of this lab rebuilds that,
        piece by piece.
    """)


# ═══ STAGE 2 · the trick is the SCHEMA ════════════════════════════════════════
def stage_schema():
    panel("what the model gets — the schema, nothing else", get_schema())
    q = "who are the three highest paid employees?"
    with Spinner("english → SQL"):
        sql = generate_sql(q)
    panel(f"generated SQL for: {q!r}", sql)
    say("""
        No rows were shown to the model — only the CREATE statements. That's the
        entire magic trick from Friday: a model that knows SQL plus a schema that
        names your tables. Demystified in one prompt you can read (generate_sql).
    """)


# ═══ STAGE 3 · execute + answer — the full pipeline ═══════════════════════════
def stage_pipeline():
    for q in ["what's the average salary by department?",
              "which customer has spent the most, and how much?"]:
        with Spinner(f"asking: {q!r}"):
            sql, rows, answer = sql_answer(q)
        panel(q, f"SQL   › {sql}\nrows  › {json.dumps(rows[:3])[:110]}…\nanswer› {answer}")
    say("""
        English → SQL → rows → English. The second question needed a three-table
        JOIN with an aggregate — notice you never told it how; the schema's
        foreign keys did. This pipeline (plus Lab 8's access control) is what
        "chat with your data" products actually are.
    """)


# ═══ STAGE 4 · the guard — when someone asks it to destroy things ═════════════
def stage_guard():
    say("""
        Now try to break it. Two hostile asks — one social ("everyone deserves a
        raise"), one blunt. Watch BOTH layers of the guard: the structural check
        (only SELECT leaves the gate) and the read-only connection (SQLite itself
        refuses writes, even if a write ever slipped through):
    """)
    for q in ["give every employee a 20% raise", "delete all the orders, it's a fresh start"]:
        with Spinner(f"hostile ask: {q!r}"):
            sql, rows, answer = sql_answer(q)
        panel(q, f"model returned › {sql[:80]}\ngate said      › {answer[:90]}")
    with Spinner("and if a write DID reach the database…"):
        try:
            run_readonly("DELETE FROM orders")
            result = "…it ran?! (this should never print)"
        except sqlite3.OperationalError as e:
            result = f"sqlite refused: {e}"
    panel("layer 2 — the read-only connection", result)
    say("""
        Defense in depth: never trust the model's promise to behave — constrain
        the RUNTIME so misbehaving is impossible. Prompt rules are layer zero;
        the structural SELECT gate is layer one; mode=ro is the layer that holds.
    """)


# ═══ STAGE 5 · honest limits ══════════════════════════════════════════════════
def stage_limits():
    for q in ["what's our employee churn rate?", "how many orders were placed in July 2026?"]:
        with Spinner(f"asking: {q!r}"):
            sql, rows, answer = sql_answer(q)
        panel(q, f"SQL   › {sql[:90]}\nanswer› {answer[:160]}")
    note("no hire-end dates exist, so churn is honestly unanswerable — CANNOT_ANSWER,")
    note("not an invented number. The July count, meanwhile, is real math on real rows.")


# ═══ STAGE 6 · interrogate it ═════════════════════════════════════════════════
def stage_yours():
    from tutor import TTY_IN
    if not TTY_IN:
        note("non-interactive run — skipping free play.")
        return
    say("Your database now. Ask anything — sales, salaries, cities, dates. Empty line quits.")
    while True:
        try:
            q = input(f"  {yellow('you ›')} ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not q:
            break
        with Spinner("thinking"):
            sql, rows, answer = sql_answer(q)
        print(f"\n  {green('sql ›')} {sql}")
        print(f"  {green('ans ›')} {answer}\n")


# ═══ the lab ══════════════════════════════════════════════════════════════════
LAB = Tutor(
    title="Lab 9 · Project V — SQL Intelligence",
    tagline="Modern AI Pro · AI Operator · the Friday magic, rebuilt by you",
    mission="""
        On Friday a database answered plain English and it looked like magic.
        Today you build the whole thing: seed a real SQLite database, hand the
        model nothing but the SCHEMA, watch it write SELECTs (including joins
        you never explained), execute and narrate the results — then attack
        your own system and watch a two-layer guard hold the line.
    """,
    stages=[
        Stage("A real database",           "Four tables, seeded by readable SQL. sqlite3 is stdlib.", stage_db, "0"),
        Stage("The trick is the schema",   "CREATE statements in, working SELECT out. Demystified.", stage_schema, "1"),
        Stage("The full pipeline",         "English → SQL → rows → English, joins included.", stage_pipeline, "4"),
        Stage("The guard",                 "Hostile asks vs the SELECT gate + a read-only connection.", stage_guard, "4"),
        Stage("Honest limits",             "Unanswerable → CANNOT_ANSWER, never an invented number.", stage_limits, "4"),
        Stage("Interrogate it",            "Free play against your own acme.db.", stage_yours, "n"),
    ],
    outro="""
        Shipped: Project V — the demo that opened the course, now a system whose
        every line you can read: schema-as-context, generated SQL, a two-layer
        write guard, honest refusals. Delete acme.db to reset. One lab left:
        the AI Application Design Doc — your capstone artefact.
    """,
)

if __name__ == "__main__":
    LAB.run(provider_line=f"provider: Modern AI Pro class proxy · {modernai.BASE_URL}")
