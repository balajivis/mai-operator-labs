# FAQ — AI Operator practice kit

The common fixes, in the order people hit them. Each heading is one problem.

## No key found / how do I set my MAI key

Your personal key (`mai_...`) reaches you in an **email from us**, or you get
it yourself on your **Level 1 kit page** —
https://study.modernaipro.com/practice/l1 — which shows it exactly once. Put
it in a `.env` file next to the scripts:

```
MAI_API_KEY=mai_your_key_here
```

In Colab, add `MAI_API_KEY` in the secrets panel (the 🔑 icon) instead. Never
paste your key into a notebook cell or commit it — `.env` is git-ignored here
on purpose.

## "This MAI key is invalid or has been rotated"

Use your newest key — each level has its own, and a new key from the kit page
replaces the old one. Can't find it? Issue a new one at
https://study.modernaipro.com/practice/l1 (the old one stops working), or
reply to your enrollment email and we'll sort it out.

## "This key's practice window has ended"

Each level's key covers the two-week course arc. Your next level comes with a
fresh key. Mid-project and need a few more days? Reply to your enrollment
email.

## "This key's practice budget is used up"

Each key carries its level's budget — 10,000 calls or 3M tokens. Your next
level's key arrives with its enrollment. Doing a real project and need more
now? Reply to your enrollment email. Check where you stand anytime with
`modernai.usage()`.

## 429 / rate limit — slow down

That's the per-minute burst limit (separate from your key's budget). Wait a few
seconds. If you're calling the model in a loop, add a small `time.sleep(2)`.

## The TA doesn't know my class / says it has no enrollment for me

The TA answers from your live account. If it says there's no enrollment,
either your registration hasn't been activated yet (finish the 5-minute
placement at https://study.modernaipro.com/placement) or you're using a key
from a different account. If neither fits, reply to your enrollment email.

## How is this different from ChatGPT

`complete()` is a plain model call, like any chat AI. `ask()` / `ask.py` is
the program's TA: it knows your enrollment, class schedule, setup checklist,
and placement, and it's grounded in this course — so "what's left in my
setup?" gets *your* answer, not a generic one.

## Do I need an OpenAI or Groq account

No — that's the point of the MAI key. Later in the program you'll learn to get
and use your own provider keys (it's an operator skill), and the `modernai.py`
docstring shows the 3-line standard-SDK equivalent so the switch is trivial.
If you DO have `GROQ_API_KEY` set for other work, that's fine — these scripts
only read `MAI_API_KEY`.

## Where do I run this — Colab or my machine

Either. Notebooks (Colab/Jupyter): use `modernai.py`. Terminal: `ask.py`.
Nothing here needs a venv or pip install — standard library only.

## python: command not found / SSL errors on macOS

Try `python3` instead of `python`. On a fresh macOS Python install, run the
`Install Certificates.command` that ships with it (in the Python folder under
Applications) if you see SSL certificate errors.

## What should I do before the first class

The 20-minute workspace setup — https://study.modernaipro.com/learn/lessons/l1-setup —
and the Level 0 primer — https://study.modernaipro.com/learn/lessons/level-0.
Then ask the TA: `python practice/ask.py "am I all set for class?"` — it checks
YOUR checklist.

## When is my class / where is my Zoom link

Ask the TA — it reads your cohort's live schedule. Join every session at
https://study.modernaipro.com/live with your course login; the calendar file
in your welcome email shows the times in your own time zone.

## git pull says merge conflict

You edited a file in place. Copy your version aside (`cp practice/ask.py my_ask.py`),
then restore the original: `git checkout -- practice/ask.py` and `git pull` again.

## Who built this / which company is behind this

[Modern AI Pro](https://modernaipro.com), the AI education company — founder &
lead instructor **Dr. Balaji Viswanathan** (two decades in AI and robotics,
former CEO of Mitra Robot, PhD in human-robot interaction). Everything you need
lives at study.modernaipro.com — your dashboard, lessons, and this practice kit.

## What comes after Level 1

The ladder continues — AI Practitioner (L2) and beyond. Ask the TA "what's
next after Operator?" or see the program page at
[modernaipro.com](https://modernaipro.com).
