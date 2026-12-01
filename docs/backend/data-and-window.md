# Saved data and window

## `%LOCALAPPDATA%\AsistentPPL`

| Path | Content |
|---|---|
| `program\<version>\` | The unpacked application (launcher) |
| `conversatii\<32 hex>.json` | `id`, `titlu`, `data`, `sesiune` (CLI session), `furnizor`, `mesaje: [{rol: user/assistant, text}]` |
| `setari.json` | `model`, `model_chatgpt`, `tema`, `gazda`, `furnizor`; defaults in `settings` |
| `cursuri.json` | Cursuri: `ultim`, `marime`, `cursuri: {met: {pagina, pozitie, citite}}`, `semne`, `insemnari` (`Library.state`) |
| `copilot\` | `COPILOT_HOME` of the app: account, CLI sessions |
| `chatgpt\` | ChatGPT account (encrypted), installation id |
| `fereastra\`, `fereastra-edge\` | Browser profile of the window |
| `jurnal.txt` | Error log, rotated at 500 KB |
| `url.txt` | Only with `--server` |

Next to the program: `cunostinte\`, `copilot\copilot.exe`, `python\python.exe`, `config.json` (company GitHub address of the build).

## Window

`show_window`: WebView2 if present (`has_webview2`; checked so that the Internet Explorer engine is never used), else Edge in app mode, else the default browser. `already_running`: one window per data folder; a second start shows the first. On exit the running CLI processes are killed.

## Switches

| Switch | Meaning |
|---|---|
| `--server` | No window; prints the address (development, tests) |
| `--cont-local` | Use this computer's Copilot account and PATH |
| `ASISTENT_RUNTIME` | Path of `copilot.exe` (required in development) |
| `ASISTENT_DATE`, `ASISTENT_PORT` | Data folder, port |
| `ASISTENT_DEPANARE`, `ASISTENT_FARA_WEBVIEW2` | Tests: debugging port, force Edge |

Development run: `app\.venv\Scripts\python app\main.py --server --cont-local` (`.venv` is made by `build.ps1`).
