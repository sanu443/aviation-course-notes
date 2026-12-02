# Testing

    powershell -ExecutionPolicy Bypass -File app\test.ps1 -NoGui

Default for agents: `-NoGui`. Only the ChatGPT part, cheap model: `.venv-test\Scripts\python.exe -m pytest tests\test_package.py --live --model gpt-6-luna -k chatgpt` (in `app\`). `-Live` asks real questions (the user's credits); GUI tests open windows. Run either only when the user asks.

| File in `app/tests/` | Checks | Needs |
|---|---|---|
| `test_unit.py` | CLI arguments, events, error texts, quiz, pages, figures | – |
| `test_auth.py` | GitHub sign-in, scripted; parts stay separate | `.venv` |
| `test_codex.py` | ChatGPT plan: Codex command line, events, sign-in, choice of subscription, the journal and its export; the real `codex.exe` reads the course folder and cannot write | `app\.runtime\codex` (else that part is skipped) |
| `test_robustness.py` | What must not go wrong: conversations survive a killed program (and the report is offered), unreadable files kept aside, daily zip, atomic save, crash events and files, journal move, search inside answers; ChatGPT sign-in settings (the real `codex.exe` refuses an API key and reports not signed in; no real sign-in is ever started), tokens never in the page or report | `app\.runtime\codex` for the `codex.exe` parts |
| `test_server.py` | HTTP API and access rules, with `fake_copilot.py` | – |
| `test_library.py` | Cursuri: contents, place, highlights, search; figures of the paragraphs used | – |
| `test_docs.py` | This documentation matches the code | – |
| `test_package.py` | Built program: same course files, DLLs, sign-in page; `-Live`: parity with Copilot CLI, and the shipped `codex.exe` answering from the courses with the app's own ChatGPT account (model `--model`, default `gpt-6-luna`; answers in `app\build\chatgpt-raspunsuri.jsonl`) | a build |
| `test_ui.py` | Page in headless Edge | GUI |
| `test_exe.py` | The final EXE | GUI, a build |

`conftest.py`: `REPO` = `cunostinte/`, `BUILT` = built program, fixture `server` = the real server with a scripted CLI and account. `fake_copilot.py` and `fake_codex.py`: a word in the question chooses the behaviour (`EROARE`, `LENT`, `FIGURA`, `BLOCAT`…).

Probing a real CLI for free: point it at a scripted local server; no account and no credits are used. Copilot: its provider variables (`copilot help providers-env`). Codex: see `Model` in `test_codex.py`.

KB checks are separate: `python tools/check_kb.py` and `python tools/eval.py` in `cunostinte/`.
