# Agent: how a question reaches a model

The assistant *is* an agent CLI in `cunostinte/`: Copilot CLI with a GitHub Copilot plan, Codex CLI with a ChatGPT plan (`App.chat` chooses by the setting `furnizor`). The app starts it, reads its output, and stops it.

| Page | Read it for |
|---|---|
| [copilot-cli.md](copilot-cli.md) | Command line, environment, sessions, events, stop and errors |
| [codex-cli.md](codex-cli.md) | The same for Codex CLI: command line, sandbox, sessions, events |

Rule: nothing is added to the prompt or tools. `test_unit.py` and `test_codex.py` check the sources for it. The one exception is the previous conversation text, sent when the CLI no longer has the session.
