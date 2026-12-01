# Agent: how a question reaches a model

The assistant *is* Copilot CLI in `cunostinte/`. The app starts it, reads its output, and stops it.

| Page | Read it for |
|---|---|
| [copilot-cli.md](copilot-cli.md) | Command line, environment, sessions, events, stop and errors |
| [chatgpt-relay.md](chatgpt-relay.md) | How the same CLI uses a ChatGPT plan |

Rule: nothing is added to the prompt or tools. `test_unit.py` checks the source for it. The one exception is the previous conversation text, sent when the CLI no longer has the session.
