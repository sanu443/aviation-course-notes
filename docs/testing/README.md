# Testing

    powershell -ExecutionPolicy Bypass -File app\test.ps1 -NoGui

Default for agents: `-NoGui`. `-Live` asks real questions (the user's credits); GUI tests open windows. Run either only when the user asks.

| File in `app/tests/` | Checks | Needs |
|---|---|---|
| `test_unit.py` | CLI arguments, events, error texts, quiz, pages, figures | – |
| `test_auth.py` | GitHub sign-in, scripted; parts stay separate | `.venv` |
| `test_chatgpt.py` | ChatGPT sign-in, tokens, relay, choice of subscription; real CLI behind a scripted OpenAI | Copilot CLI installed |
| `test_server.py` | HTTP API and access rules, with `fake_copilot.py` | – |
| `test_library.py` | Cursuri: contents, place, highlights, search; figures of the paragraphs used | – |
| `test_docs.py` | This documentation matches the code | – |
| `test_package.py` | Built program: same course files, DLLs, sign-in page; `-Live`: parity with the CLI | a build |
| `test_ui.py` | Page in headless Edge | GUI |
| `test_exe.py` | The final EXE | GUI, a build |

`conftest.py`: `REPO` = `cunostinte/`, `BUILT` = built program, fixture `server` = the real server with a scripted CLI and account. `fake_copilot.py`: a word in the question chooses its behaviour (`EROARE`, `LENT`, `FIGURA`…).

Probing the real CLI for free: point `COPILOT_PROVIDER_BASE_URL` at a scripted local server, as `test_chatgpt.py` does; no account and no credits are used.

KB checks are separate: `python tools/check_kb.py` and `python tools/eval.py` in `cunostinte/`.
