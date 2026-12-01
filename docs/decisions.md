# Decisions

| Decision | Reason |
|---|---|
| Only a wrapper over the compiled Copilot CLI | Answers must be the same as asking in the folder; an earlier version with its own prompt and tools was dropped |
| ChatGPT through the same CLI, not a second agent | Keeps that parity; the CLI supports other model providers officially |
| ChatGPT by OpenAI's local-app flow, not by Codex | Nothing installed on the computer; documented by OpenAI |
| No Claude sign-in | Forbidden to third-party apps, see [authentication/claude-subscription.md](authentication/claude-subscription.md) |
| A conversation that changes subscription gets a new CLI session | Encrypted reasoning of one provider is unusable by another |
| Course folder separate from the app, not a separate git repository | A nested repository would drop the courses from the GitHub repository; a short root file with an ignore line plus `intreaba.cmd` is enough |
| Compiled `python` that runs only `tools/kb.py` | No Python on the target computer, and the pre-approved command cannot run other code |
| GitHub sign-out may keep the token | The CLI installed on the computer uses the same Credential Manager entry |
| Figures come from the model (`cunostinte/`), the page adds them only when it showed none | Same answer in a terminal and in the app; the saved text stays the CLI's |
| Reader data in a file, not in `localStorage` | The port changes at each start, so the browser forgets it |
| Figures and source buttons only decorate | The text stays exactly the CLI's answer |
