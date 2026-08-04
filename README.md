# AI Operator — Practice Kit

The hands-on kit for Modern AI Pro's **Level 1 · AI Operator** program: your
personal practice TA and a one-file model client, powered by the personal
`mai_...` key from your welcome email. No provider signups needed.

## Setup (2 minutes)

```bash
git clone https://github.com/balajivis/operator.git
cd operator
cp .env.example .env        # then paste your MAI key into MAI_API_KEY
```

No git? Same files, direct download:

```bash
curl -O https://learn.modernaipro.com/practice/ask.py
curl -O https://learn.modernaipro.com/practice/modernai.py
```

## Your TA — `practice/ask.py`

```bash
python practice/ask.py                          # interactive, remembers the chat
python practice/ask.py "when does my class start?"
python practice/ask.py "why this error?" < err.txt
```

It knows **your** enrollment, class schedule, setup checklist, and placement —
that's your personal key at work. Ask it anything about the program, the
pre-work, or a concept from class.

## Notebooks — `practice/modernai.py`

One cell in Colab or Jupyter:

```python
import urllib.request
urllib.request.urlretrieve("https://learn.modernaipro.com/practice/modernai.py", "modernai.py")

import modernai
print(modernai.ask("What's left in my setup before Friday?"))
print(modernai.complete("Explain embeddings in two sentences"))
modernai.usage()        # your monthly meter
```

In Colab, add `MAI_API_KEY` in the secrets panel (the 🔑 icon) once.

## Your meter

Practice is free and generous — 10,000 calls or 3M tokens a month. If you ever
hit the cap, the error message says exactly when access re-opens. `modernai.usage()`
shows where you stand. Under the hood this is the standard OpenAI-compatible
API — the `modernai.py` docstring shows the 3-line official-SDK equivalent, and
graduating to your own provider key later is changing two strings.

## Before your first class

Do the 20-minute workspace setup: **https://study.modernaipro.com/learn/lessons/l1-setup**
and read the Level 0 primer: **https://study.modernaipro.com/learn/lessons/level-0**

---

*Updates ship here — `git pull` gets them. Canonical source for the two practice
files; the copies at `learn.modernaipro.com/practice/` mirror this repo.*
