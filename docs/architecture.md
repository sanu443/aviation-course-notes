# Architecture

```
Asistent-Aeroclubul-Romaniei.exe   launcher: unpacks once per version, starts the program
  └ AsistentPPL.exe  (main.py)     window + local web server on 127.0.0.1
       ├ web/                      page shown in the window
       ├ knowledge.py              figures, source pages, quiz for the page
       ├ library.py                Cursuri tab: contents, search, saved place and highlights
       ├ auth.py                   GitHub account        ─┐ chosen by setting `furnizor`
       ├ chatgpt.py                ChatGPT account       ─┘
       ├ agent.py ── copilot.exe   one process per question, working directory = cunostinte/
       │                 └ python tools/kb.py …   (bundled python.exe, runs only that)
       └ chatgpt_relay.py          only for ChatGPT: copilot.exe → 127.0.0.1 → api.openai.com
```

| Part | Files | Knows nothing about |
|---|---|---|
| Knowledge base | `cunostinte/` | the app |
| Questions | `app/agent.py`, `app/chatgpt_relay.py` | accounts' UI, the page |
| Authentication | `app/auth.py`, `app/chatgpt.py` | questions, courses |
| Interface | `app/main.py`, `app/knowledge.py`, `app/library.py`, `app/web/` | how models are called |
| Shared | `app/copilot_runtime.py` | environment of `copilot.exe`, error texts |

## One question, end to end

1. `app.js:trimite` posts `{id, text}` to `/api/chat` and reads JSON lines.
2. `main.py:App.chat` saves the question, reads the chosen subscription, and starts `Agent.chat` in a thread. If the conversation last used the other subscription it gets a new CLI session id.
3. ChatGPT only: `App.chatgpt_model` picks the model and `Relay.env` gives the variables that point the CLI at the relay.
4. `Agent.chat` starts `copilot.exe --prompt=… --session-id …` in `cunostinte/`. If the CLI does not know the session, the last messages are put before the question.
5. The CLI reads `cunostinte/AGENTS.md` and runs `python tools/kb.py ask …`, pre-approved by `--allow-tool shell(python:*)`.
6. `Turn.feed` turns the CLI's JSON lines into page events: `pas` (status), `delta` (text), `sterge` (drop text written before a search).
7. `App.chat` saves the answer and sends `gata` or `eroare`. The page renders Markdown, formulas, figures ([how](ui/figures.md)) and source buttons.

## Startup

`main` → single instance check (`already_running`) → `App` loads modules in the background → server → `show_window` (WebView2, else Edge app mode, else the browser). The page polls `/api/stare` until ready, then shows sign-in or chat.
