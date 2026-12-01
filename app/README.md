# Application source

Windows desktop app around GitHub Copilot CLI running in `../cunostinte`. Rules and index: [AGENTS.md](../AGENTS.md). Every file and function: [code map](../docs/code-map.md).

| Change… | In | Read first |
|---|---|---|
| What the page shows | `web/` | [ui](../docs/ui/README.md) |
| Cursuri tab | `library.py`, `web/cursuri.js` | [courses](../docs/ui/courses.md) |
| Figures under answers, quiz, source pages | `knowledge.py` | [figures](../docs/ui/figures.md), [quiz](../docs/ui/quiz.md) |
| Server, endpoints, saved files, window | `main.py` | [backend](../docs/backend/README.md) |
| How a question reaches the CLI | `agent.py`, `copilot_runtime.py`, `chatgpt_relay.py` | [agent](../docs/agent/README.md) |
| Sign-in | `auth.py`, `chatgpt.py` | [authentication](../docs/authentication/README.md) |
| EXE | `build.ps1`, `pack.py`, `launcher/` | [build](../docs/build/README.md) |
| Tests | `tests/` | [testing](../docs/testing/README.md) |

    powershell -ExecutionPolicy Bypass -File app\build.ps1
    powershell -ExecutionPolicy Bypass -File app\test.ps1 -NoGui
