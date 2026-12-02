# Running Copilot CLI (`app/agent.py`)

## Command (`cli_command`)

`copilot.exe --prompt=<question> --session-id <uuid> --allow-tool shell(python:*) --output-format json --stream on --no-color --no-auto-update [--model <id>]`

- `--prompt=` joined, so a question starting with `-` stays a question.
- `--model` only when not `auto`.
- Working directory: the course folder. Non-interactive, so anything not pre-approved is refused: the model can run the search, not edit files or read outside the folder.

## Environment (`environment` in `app/copilot_runtime.py`)

PATH = bundled `python` + Windows + Windows PowerShell only; `COPILOT_HOME` = `<data>\copilot`; `GH_CONFIG_DIR` = `<data>\copilot\fara-gh` (no `gh` login of the computer); GitHub token variables and every `COPILOT_*` of the computer removed; `COPILOT_AUTO_UPDATE=false`, `COPILOT_DISABLE_RESUME_AUTO_CD=1`. In development (not frozen) there is no bundled `python` next to `cunostinte/`, so run with `--cont-local` to use the PATH of the computer.

`app/python_kb.py` is that bundled `python`: it accepts `python tools/kb.py …` and refuses everything else.

## Sessions

Each conversation has a CLI session id (`sesiune`); the CLI keeps the history. `Agent.known` checks it still exists; otherwise the last 6 messages (1500 characters each) go inside `<conversatia_anterioara>` (`with_history`). Changing the subscription inside a conversation starts a new session the same way.

## Events read by `Turn.feed` (one JSON per line; others ignored)

| CLI event | Effect |
|---|---|
| `assistant.message_delta` | `delta`: text to the page |
| `assistant.message` with `toolRequests` | `sterge`: text before a search is not the answer |
| `assistant.message` | Final text (replaces the streamed one if different) |
| `tool.execution_start` | `pas`: Romanian status from `activity` |
| `session.error` | Error text |
| `tool.execution_complete` with `success: false` | journal event `comanda_esuata` |
| `result` | End, exit code |

Events with `agentId` or `parentToolCallId` (helper agents) are skipped.

## Stop, time limit, errors

`run_cli`: a watcher thread kills the whole process tree on stop or after `TIME_LIMIT` (10 minutes). After `result`, the CLI gets 10 s to save its session. No answer, an error event without a final text, or no `result` → `CopilotError`, shown through `friendly`.

## Journal events

`Agent.chat` writes `cli_pornit` (arguments without the question, folder, whether the session was known, whether history was added) and `cli_oprit` (exit code, number of commands, whether `result` came, CLI error, last 1500 characters of stderr); `Turn.feed` writes `comanda`, `comanda_esuata`, `cli_eroare`, all with `cli='copilot'`. Format and reading: [journal.md](../backend/journal.md).

Not implemented: the app does not set a system prompt, does not pass `--allow-all`/`--yolo`, does not use the SDK to ask questions (the SDK in `auth.py` is only for the account), and does not retry a failed question.
