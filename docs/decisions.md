# Decisions

| Decision | Reason |
|---|---|
| Only a wrapper over a compiled agent CLI | Answers must be the same as asking in the folder; an earlier version with its own prompt and tools was dropped |
| ChatGPT through Codex CLI (since 2026-12-02), not through Copilot CLI with a relay | The user asked for it: Codex is OpenAI's supported agent for ChatGPT plans; the relay used a preview API never tried with a real account and needing OpenAI's approval for private apps |
| `codex.exe` and its code-mode host shipped inside the EXE (about +185 MB) | Management installs nothing |
| Codex in its read-only sandbox, never the bypass switch | The assistant must not change the computer; the course search only reads |
| A journal for agents, exported with one button | The app goes to people who cannot debug it; the report must show the cause without a call |
| Right-click menus and „Întreabă asistentul" buttons compose the question from what is on screen | Non-technical users should not copy text between parts of the app; the text is shown as the user's own message, nothing hidden is added |
| A question from Cursuri or Chestionar opens a new conversation | The user asked for it: such a question is about one passage or one exam question and must not be answered in the context of an earlier, unrelated conversation |
| Each course page named once per answer, done by the page (`oSinguraData`), not by changing `cunostinte/AGENTS.md` | Short answers showed the same page many times (after every paragraph and in „Surse:"); the „Surse din curs" card lists them all anyway, and the instructions stay the same for `intreaba.cmd` |
| The model is chosen in the question box, not in the account menu | Like ChatGPT; the user changes it often (cost) |
| Only a light (default) and a dark theme | The user asked for it; a Solarized theme was tried and removed |
| Sober, formal look and wording | The user is senior and authoritative ([ui](ui/README.md#look-and-wording)) |
| ChatGPT default model is the light one (`gpt-6-luna`), not `auto` | `auto` always runs the account's strongest everyday model (`gpt-6.2-sol`), it does not route per question; in tests Luna answered the course questions as well at about 1/20 of the plan's usage, and the plan is shared with the manager's other use |
| Codex features a question does not need are switched off (`LEAN`), web search included | Codex resends its prompt at every step; answers must come only from the courses |
| Plan usage read from `codex app-server`, not from chatgpt.com with the tokens | No request of our own with the account's tokens; Codex is the supported client |
| Sign-in by `codex login`, not by `account/login/start` of `codex app-server` | `codex login` is documented, works, and is the smaller change; the app-server login is the alternative if ever needed (for example a sign-in inside the app's own window). Usage is already read through `app-server` |
| Codex forced to a ChatGPT sign-in with tokens in a file | `forced_login_method` refuses an API key; `cli_auth_credentials_store="file"` keeps the tokens where `CodexAccount._status` looks ([chatgpt.md](authentication/chatgpt.md#security)) |
| Conversations: fsync, damaged files moved aside, one zip a day | Non-technical users must not lose work to a crash or a power cut ([data](backend/data-and-window.md#durability)); journal and crash files share one folder so the launcher and the report find them ([journal](backend/journal.md)) |
| No Claude sign-in | Forbidden to third-party apps, see [authentication/claude-subscription.md](authentication/claude-subscription.md) |
| A conversation that changes subscription gets a new CLI session | Encrypted reasoning of one provider is unusable by another |
| Course folder separate from the app, not a separate git repository | A nested repository would drop the courses from the GitHub repository; a short root file with an ignore line plus `intreaba.cmd` is enough |
| Compiled `python` that runs only `tools/kb.py` | No Python on the target computer, and the pre-approved command cannot run other code |
| GitHub sign-out may keep the token | The CLI installed on the computer uses the same Credential Manager entry |
| Figures come from the model (`cunostinte/`), the page adds them only when it showed none | Same answer in a terminal and in the app; the saved text stays the CLI's |
| Reader data in a file, not in `localStorage` | The port changes at each start, so the browser forgets it |
| Figures and source buttons only decorate | The text stays exactly the CLI's answer |
