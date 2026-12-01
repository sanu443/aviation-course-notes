# Running Copilot CLI (`app/agent.py`)

## Command (`cli_command`)

`copilot.exe --prompt=<question> --session-id <uuid> --allow-tool shell(python:*) --output-format json --stream on --no-color --no-auto-update [--model <id>]`

- `--prompt=` joined, so a question starting with `-` stays a question.
- `--model` only when not `auto`.
- Working directory: the course folder. Non-interactive, so anything not pre-approved is refused: the model can run the search, not edit files or read outside the folder.

## Environment (`environment` in `app/copilot_runtime.py`)

PATH = bundled `python` + Windows only; `COPILOT_HOME` = the app's data folder; tokens and `COPILOT_*` of the computer removed; no updates. `extra` is added last (ChatGPT relay). In development (not frozen) there is no bundled `python` next to `cunostinte/`, so run with `--cont-local` to use the PATH of the computer.

`app/python_kb.py` is that bundled `python`: it accepts `python tools/kb.py …` and refuses everything else.

## Sessions

Each conversation has a CLI session id (`sesiune`); the CLI keeps the history. `Agent.known` checks it still exists; otherwise the last 6 messages (1500 characters each) go inside `<conversatia_anterioara>`. Changing the subscription inside a conversation starts a new session the same way.

## Events read by `Turn.feed` (one JSON per line; others ignored)

| CLI event | Effect |
|---|---|
| `assistant.message_delta` | `delta`: text to the page |
| `assistant.message` with `toolRequests` | `sterge`: text before a search is not the answer |
| `assistant.message` | Final text (replaces the streamed one if different) |
| `tool.execution_start` | `pas`: Romanian status from `activity` |
| `session.error` | Error text |
| `result` | End, exit code |

Events with `agentId` or `parentToolCallId` (helper agents) are skipped.

## Stop, time limit, errors

A watcher thread kills the whole process tree on stop or after `TIME_LIMIT` (10 minutes). After `result`, the CLI gets 10 s to save its session. No answer, an error event without a final text, or no `result` → `CopilotError`, shown through `friendly`.
