# Running Codex CLI (`app/codex_agent.py`)

With a ChatGPT plan the assistant is OpenAI's Codex CLI (`codex.exe`, shipped in the EXE), run in the course folder. Like Copilot CLI it reads `cunostinte/AGENTS.md` by itself and runs `python tools/kb.py …`. Facts below were checked with Codex CLI 0.173.0.

## Command (`codex_command`, `codex_args`)

    codex.exe exec [resume] --json --skip-git-repo-check -c sandbox_mode="read-only" -c approval_policy="never"
              -c windows.sandbox="unelevated" -c allow_login_shell=false -c features.sleep_tool=false … -c web_search="disabled"
              [-m <model>] [<session>] -

- The question comes on stdin (the final `-`): its first character and its length never matter.
- `-m` only when the model is not `auto`. `auto` = no `-m` = the account's first listed model (`gpt-6.2-sol` on a Plus plan, every time): Codex does not pick a cheaper model per question. The default setting is therefore the light model, see [chatgpt.md](../authentication/chatgpt.md).
- The `-c` values are `SETTINGS` (what Codex may do) and `LEAN` (what a question does not need) in `app/codex_runtime.py`.

## What a question costs (`LEAN`)

Codex sends its whole prompt again at every step, and each `kb.py` call is one more step. Codex's own prompt is most of it: about 54 000 characters for Luna (≈ 14 000 tokens), next to 7 000 of `cunostinte/AGENTS.md`. `LEAN` switches off what a course question never uses (apps, plugins, image generation, the sleep tool, the bundled skills list: −11 %) and web search (answers come only from the courses; in a test Sol searched the web and cited sites). Measure with `codex debug prompt-input -c model="…" test` in a folder holding only `AGENTS.md` (with a git root above it, the parent `AGENTS.md` is added too). The multi-agent text cannot be switched off by a setting.

Measured on 2026-12-02 (Plus plan; 8 questions: plain-language, two official exam questions, legislation):

| Model | Correct | Input tokens per question (cached) | Steps | 5-hour limit used |
|---|---|---|---|---|
| `gpt-6-luna` | 8/8 after the course-folder fixes (one exam question 1/3 before) | ≈ 25–30k (≈ 50 %) | mostly 1 | ≈ 45 questions: 1 % |
| `auto` = `gpt-6.2-sol` | 8/8 | ≈ 64k (≈ 60 %) | 3 | 8 questions: 6 % |

## Code mode

ChatGPT models run commands through Codex's „code mode" tool (`exec`, JavaScript calling `tools.exec_command`), which runs in `codex-code-mode-host.exe` next to `codex.exe`. If that file is missing every command fails with `failed to spawn code-mode host` (journal `cli_eroare`, `comenzi: 0`) and the model answers from memory, saying it could not read the files. The scripted model of the tests calls the plain shell tool, so only `test_package.py` checking the file guards this.

## Sandbox (why these settings)

- `read-only`: commands may read the course folder, never write. `test_codex.py` checks both with the real `codex.exe`.
- On Windows this works only with Codex's sandbox. Without `windows.sandbox` every command is refused with `rejected: blocked by policy`. `unelevated` needs no administrator rights.
- Nothing is writable inside the sandbox, not even the temp folder. `tools/kb.py` therefore only reads its index cache there; `App.check_kb` runs the search once at start, outside the sandbox, which writes that cache.
- `allow_login_shell=false`: PowerShell profiles of the computer are not run (they fail in the sandbox and add noise).

## Environment (`codex_environment`)

PATH = bundled `python` + Windows only; `CODEX_HOME` = `%LOCALAPPDATA%\AsistentPPL\codex`; `OPENAI_API_KEY` and `CODEX_*` of the computer removed. With `--cont-local` (development) the PATH of the computer is kept and `CODEX_HOME` is the computer's (`~/.codex`, or its own `CODEX_HOME`), via `codex_home`.

## Sessions

Codex names the session itself (`thread.started`). `CodexAgent.chat` keeps it in the conversation as `sesiune_codex` and continues with `exec resume <id>`. No session yet, or Codex answers `no rollout found` → a new session, with the last messages given back by `with_history` (in `app/agent.py`). Changing the subscription inside a conversation drops both sessions the same way.

## Events read by `CodexTurn.feed` (one JSON per line; others ignored)

| Codex event | Effect |
|---|---|
| `thread.started` | session id |
| `item.started`, item `command_execution` | `pas`: Romanian status from `activity` |
| `item.completed`, item `command_execution` | journal event `comanda` (with the output if it failed) |
| `item.completed`, item `agent_message` | the answer; a later message replaces an earlier progress note (`sterge` + `delta`) |
| `item.started`, item `web_search`, `mcp_tool_call`, `file_change` | counted as a command, journal `comanda`; status „Caut pe internet…” or „Consult materialele…” (should not happen: web search is off, the sandbox is read-only) |
| `error`, item `error` | journal; texts matching `PASSING` (retries, model metadata) are not errors |
| `turn.failed` | the error of the turn |
| `turn.completed` | end, token usage |

Codex sends whole messages, not letters: the answer appears at once.

## Stop, time limit, errors

`run_cli` (shared with Copilot, in `app/agent.py`): a watcher kills the process tree on stop or after `TIME_LIMIT`. A failed turn, no answer or no final event → `CopilotError` with Codex's text, turned into Romanian by `chatgpt_kind` and `CHATGPT_MESSAGES`.

Probing the real CLI for free: `-c model_provider=… -c model_providers.<name>={base_url=…, wire_api="responses"}` pointed at a scripted local server, as `Model` in `test_codex.py` does.

Not implemented: no `--dangerously-bypass-approvals-and-sandbox`, no API key (`OPENAI_API_KEY` is removed from the environment), no use of Codex's own login UI; the account is handled by [`CodexAccount`](../authentication/chatgpt.md).
