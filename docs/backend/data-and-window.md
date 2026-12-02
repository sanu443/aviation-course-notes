# Saved data and window

## `%LOCALAPPDATA%\AsistentPPL`

| Path | Content |
|---|---|
| `program\<version>\` | The unpacked application (launcher) |
| `conversatii\<32 hex>.json` | `id`, `titlu`, `data`, `sesiune` (Copilot session), `sesiune_codex`, `furnizor`, `mesaje: [{rol: user/assistant, text}]` |
| `setari.json` | `model`, `model_chatgpt`, `tema`, `gazda`, `furnizor`; defaults in `settings` (`tema`: `light`) |
| `cursuri.json` | Cursuri: `ultim`, `marime`, `cursuri: {met: {pagina, pozitie, citite}}`, `semne`, `insemnari` (`Library.state`) |
| `copilot\` | `COPILOT_HOME` of the app: account, CLI sessions |
| `codex\` | `CODEX_HOME` of the app: ChatGPT account, Codex sessions |
| `fereastra\`, `fereastra-edge\` | Browser profile of the window |
| `conversatii\<id>.json.deteriorat-<time>` | A conversation that could not be read, moved aside by `load_conv`; never overwritten, kept for the developer |
| `copii-conversatii\conversatii-YYYYMMDD.zip` | Daily copy of all conversations (`backup_conversations`); the newest 7 (`KEEP_BACKUPS`) |
| `jurnal\` | The [journal](journal.md) (`jurnal.jsonl`, rotated at 1 MB to `.vechi`) and the crash files (`rulare.json`, `cadere-python*.txt`, `lansator.txt`) |
| `url.txt` | Only with `--server` |

Next to the program: `cunostinte\`, `copilot\copilot.exe`, `codex\codex.exe` + `codex-code-mode-host.exe`, `python\python.exe`, `config.json` (company GitHub address of the build).

## Durability

- `save_json` writes `<file>.tmp`, `flush` + `fsync`, then `os.replace`: after a crash or power cut the file is the old or the new one, never half of each.
- A conversation file that cannot be read is moved aside (`load_conv`, used by `chat`), journaled as `conversatie_deteriorata`, and the conversation starts empty; the damaged file is never overwritten. In the list (`api_conversatii`) an unreadable file is skipped and journaled once as `conversatie_ilizibila`.
- At start, `App._load` calls `backup_conversations`: one zip per day in `copii-conversatii\`, only if none exists for today and there are conversations; all but the newest 7 are deleted. A failure is journaled (`copie_conversatii_esuata`) and does not stop the start.

Not done: no cloud or network copy (the zips are on the same disk, so they do not protect against losing the computer); deleting a conversation is final (`api_stergere` removes the file; it survives only in the daily zips until they rotate out); copies are made only once a day, at start, so a computer left running for days has no newer copy; there is no screen to restore a copy, it is done by hand from the zip.

## Window

`show_window`: WebView2 if present (`has_webview2`; checked so that the Internet Explorer engine is never used), else Edge in app mode, else the default browser. `already_running`: one window per data folder; a second start shows the first. On exit the running CLI processes are killed. The page hides the browser's own right-click menu except in text boxes (`meniuCtx`).

## Switches

| Switch | Meaning |
|---|---|
| `--server` | No window; prints the address (development, tests) |
| `--cont-local` | Use this computer's Copilot and Codex accounts and PATH |
| `ASISTENT_RUNTIME`, `ASISTENT_CODEX` | Paths of `copilot.exe` and `codex.exe` (required in development) |
| `ASISTENT_DATE`, `ASISTENT_PORT` | Data folder, port |
| `ASISTENT_DEPANARE`, `ASISTENT_FARA_WEBVIEW2`, `ASISTENT_EXPORT` | Tests: debugging port, force Edge, folder for exported reports |

Development run: `app\.venv\Scripts\python app\main.py --server --cont-local` (`.venv` is made by `build.ps1`).
