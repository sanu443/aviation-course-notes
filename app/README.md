# Application source

Windows desktop app around GitHub Copilot CLI or Codex CLI running in `../cunostinte`. Rules and index: [AGENTS.md](../AGENTS.md). Every file and function: [code map](../docs/code-map.md).

| Change… | In | Read first |
|---|---|---|
| What the page shows | `web/` | [ui](../docs/ui/README.md) |
| Look, wording, themes (light, dark) | `web/style.css`, `web/index.html` | [ui: look and wording](../docs/ui/README.md#look-and-wording) |
| Question box, model button, account menu | `web/index.html`, `web/app.js` | [screens](../docs/ui/screens.md), [question box](../docs/ui/question-box.md) |
| How an answer cites course pages | `web/app.js` (`randeaza`, `oSinguraData`, `surse`) | [rendering](../docs/ui/rendering.md), [sources](../docs/ui/sources.md) |
| Cursuri tab | `library.py`, `web/cursuri.js` | [courses](../docs/ui/courses.md) |
| Figures in answers, quiz, source pages | `knowledge.py`, `../cunostinte/AGENTS.md` („Figuri") | [figures](../docs/ui/figures.md), [quiz](../docs/ui/quiz.md) |
| Server, endpoints, saved files, window | `main.py` | [backend](../docs/backend/README.md) |
| How a question reaches the CLI | `agent.py`, `copilot_runtime.py` (Copilot); `codex_agent.py`, `codex_runtime.py` (ChatGPT) | [agent](../docs/agent/README.md) |
| Sign-in | `auth.py`, `codex_account.py` | [authentication](../docs/authentication/README.md) |
| What is logged, the exported report | `journal.py` | [journal](../docs/backend/journal.md) |
| EXE | `build.ps1`, `pack.py`, `launcher/` | [build](../docs/build/README.md) |
| Tests | `tests/` | [testing](../docs/testing/README.md) |

## What the app does

- Sign-in once with a ChatGPT plan or GitHub Copilot; the subscription can be switched in the account menu.
- Conversations about the courses, kept on the computer: listed by day, renamable, searchable by words (also inside the answers, case and diacritics ignored), saved safely (a copy every day, a damaged file is kept aside). The sidebar and the side panel can be resized by dragging. Answers stream in with formulas, figures and the course pages they come from („Surse din curs"; a page opens beside the conversation with the paragraphs used highlighted). Each course page is named once per answer.
- The model is chosen in the question box, as in ChatGPT. With ChatGPT the plan's usage shows under the box, with alerts at 50, 75 and 90 %.
- Cursuri: reader with contents, search, saved place, bookmarks, highlights and notes.
- Chestionar: official and unofficial question sets, answers checked on the spot.
- Asking about what is on screen (a selection, a page, a quiz question) with a button or right-click. A question from Cursuri or Chestionar always opens a new conversation.
- „Salvează Log-ul": a diagnostic report on the Desktop for whoever maintains the app; „Folderul cu log-uri" opens the folder. After a crash the next start offers the report by itself.
- Light theme (default) or dark.

## Build and test

    powershell -ExecutionPolicy Bypass -File app\build.ps1
    powershell -ExecutionPolicy Bypass -File app\test.ps1 -NoGui
