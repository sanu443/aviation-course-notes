# Architecture

```
Asistent-Aeroclubul-Romaniei.exe   launcher: unpacks once per version, starts the program
  └ AsistentPPL.exe  (main.py)     window + local web server on 127.0.0.1
       ├ web/                      page shown in the window
       ├ knowledge.py              figures, source pages, quiz for the page
       ├ library.py                Cursuri tab: contents, search, saved place and highlights
       ├ auth.py                   GitHub account        ─┐ chosen by setting `furnizor`
       ├ codex_account.py          ChatGPT account       ─┘ (through `codex.exe login`)
       ├ agent.py ── copilot.exe   GitHub: one process per question, working directory = cunostinte/
       ├ codex_agent.py ── codex.exe   ChatGPT: the same, in Codex's read-only sandbox
       │                 └ python tools/kb.py …   (bundled python.exe, runs only that)
       └ journal.py                every step as one line of jurnal.jsonl; the report a user can send
```

| Part | Files | Knows nothing about |
|---|---|---|
| Knowledge base | `cunostinte/` | the app |
| Questions | `app/agent.py`, `app/codex_agent.py` | accounts' UI, the page |
| Authentication | `app/auth.py`, `app/codex_account.py` | questions, courses |
| Interface | `app/main.py`, `app/knowledge.py`, `app/library.py`, `app/web/` | how models are called |
| Shared | `app/copilot_runtime.py`, `app/codex_runtime.py`, `app/journal.py` | environment of the CLIs, error texts, the journal |

## One question, end to end

1. `app.js:trimite` posts `{id, text}` to `/api/chat` and reads JSON lines.
2. `main.py:App.chat` saves the question, reads the chosen subscription, and starts `Agent.chat` (GitHub) or `CodexAgent.chat` (ChatGPT) in a thread. If the conversation last used the other subscription its CLI sessions are dropped.
3. ChatGPT: `codex.exe exec` gets the question on stdin; the rest is the same ([codex-cli.md](agent/codex-cli.md)).
4. `Agent.chat` starts `copilot.exe --prompt=… --session-id …` in `cunostinte/`. If the CLI does not know the session, the last messages are put before the question.
5. The CLI reads `cunostinte/AGENTS.md` and runs `python tools/kb.py ask …`, pre-approved by `--allow-tool shell(python:*)`.
6. `Turn.feed` turns the CLI's JSON lines into page events: `pas` (status), `delta` (text), `sterge` (drop text written before a search).
7. `App.chat` saves the answer and sends `gata` or `eroare`; each step above is one event in the [journal](backend/journal.md). The page renders Markdown, formulas, figures ([how](ui/figures.md)) and the „Surse din curs" card; the first source opens beside the answer with its paragraphs highlighted ([sources](ui/sources.md)).

## Startup

`main` → single instance check (`already_running`) → `App` loads modules in the background and checks the course folder (`App.check_kb`) → server → `show_window` (WebView2, else Edge app mode, else the browser). The page polls `/api/stare` until ready, then shows sign-in or chat.
