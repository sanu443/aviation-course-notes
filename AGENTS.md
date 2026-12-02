# Asistent Aeroclubul României: developer index

> **Started in `cunostinte/`? Ignore this file.** It is for developing the app. Follow `cunostinte/AGENTS.md` only.

A Windows desktop app (one EXE, Romanian UI) that answers pilot-course questions. It wraps a compiled agent CLI run in the course folder: GitHub Copilot CLI (GitHub Copilot plan) or OpenAI Codex CLI (ChatGPT plan).

## Find your way (stop at the first level that is enough)

This file → a topic `README.md` → one leaf page → the code it names. Leaves name functions, not line numbers: grep the name.

| You want to… | Read |
|---|---|
| Work in `app/`: which file is which, run, build, test | [app/README.md](app/README.md) |
| Understand the whole, follow one question end to end | [docs/architecture.md](docs/architecture.md) |
| Know which file or function does X | [docs/code-map.md](docs/code-map.md) |
| Sign-in, accounts, tokens, adding a subscription | [docs/authentication/README.md](docs/authentication/README.md) |
| How the model is called: Copilot CLI, Codex CLI, arguments, events | [docs/agent/README.md](docs/agent/README.md) |
| Read a diagnostic report („jurnal") sent by a user | [docs/backend/journal.md](docs/backend/journal.md) |
| Local server, HTTP API, saved files, window | [docs/backend/README.md](docs/backend/README.md) |
| Screens, rendering, source panel, quiz; look, wording, themes, the model button | [docs/ui/README.md](docs/ui/README.md) |
| Cursuri tab: reader, saved place, highlights, notes | [docs/ui/courses.md](docs/ui/courses.md) |
| How an answer shows the figures of its paragraphs | [docs/ui/figures.md](docs/ui/figures.md) |
| Courses, search, adding or fixing course content | [docs/knowledge-base/README.md](docs/knowledge-base/README.md) |
| Build the EXE, launcher, packaging | [docs/build/README.md](docs/build/README.md) |
| Run or write tests | [docs/testing/README.md](docs/testing/README.md) |
| Why something is the way it is | [docs/decisions.md](docs/decisions.md) |

## Folders

| Folder | Content |
|---|---|
| `cunostinte/` | The knowledge base and nothing else: its own `AGENTS.md`, `INDEX.md`, `kb/`, `tools/`, original courses. Run an agent **here** to ask course questions. Shipped byte for byte in the EXE. |
| `app/` | Application source, tests, build scripts; [app/README.md](app/README.md) says which file and page for which task. Generated and ignored by git: `.venv`, `.venv-test`, `.runtime`, `build`, `dist`. |
| `docs/` | This documentation. |
| `intreaba.cmd` | Starts Copilot CLI in `cunostinte/`, hiding this parent folder from it. |

## Rules

- The app is only a wrapper: no system prompt, no tools, no suggested questions of its own. Change answers through `cunostinte/`, never in `app/agent.py` or `app/codex_agent.py`.
- Keep the parts separate (knowledge base, questions, authentication, interface); a test checks the imports.
- User-visible text is Romanian (formal „dvs."); code, comments and these docs are English. KB content is Romanian.
- Never write inside `cunostinte/` for an app change. Anything put there becomes visible to the model and ships in the EXE.
- Label every exam question official or unofficial.
- Tests: `app\test.ps1 -NoGui`. No `-Live` (spends the user's credits) and no GUI tests unless asked.
- After a code change update the leaf that describes it; `app/tests/test_docs.py` fails on dead links, missing files, undocumented endpoints and unknown function names.
- Do not name a page `claude.md` or `agents.md`: on Windows agents load it as instructions.
