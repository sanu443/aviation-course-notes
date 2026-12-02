# Code map

## app/

| File | Role | Main names |
|---|---|---|
| `main.py` | Server, API, conversations, window, start | `App`, `App.check_kb`, `App.state`, `Handler`, `settings`, `set_settings`, `conv_path`, `save_json`, `load_conv`, `backup_conversations`, `fold`, `fragment`, `App.api_conversatii`, `App.api_cadere_vazuta`, `App.api_jurnal_folder`, `show_window`, `already_running`, `has_webview2`, `main` |
| `agent.py` | Runs Copilot CLI once per question; helpers for both CLIs | `Agent.chat`, `Agent.known`, `Agent.kill_all`, `Turn.feed`, `cli_command`, `activity`, `run_cli`, `kill`, `with_history`, `TIME_LIMIT` |
| `codex_agent.py` | Runs Codex CLI once per question (ChatGPT plan) | `CodexAgent.chat`, `CodexAgent.kill_all`, `CodexTurn.feed`, `codex_command`, `PASSING` |
| `codex_runtime.py` | Codex settings (read-only sandbox, ChatGPT-only login, tokens in a file) and environment | `SETTINGS`, `LEAN`, `codex_environment`, `codex_args`, `codex_home` |
| `copilot_runtime.py` | CLI environment, Romanian errors | `environment`, `kind`, `chatgpt_kind`, `friendly`, `MESSAGES`, `CHATGPT_MESSAGES`, `NO_ACCESS`, `CopilotError` |
| `auth.py` | GitHub sign-in, status, models, sign-out | `Account`, `Account.begin_login`, `Account.status`, `Account.models`, `Account.logout` |
| `codex_account.py` | ChatGPT sign-in, status, models (`ECONOMIC`), the plan's usage, sign-out, through `codex.exe` | `CodexAccount`, `CodexAccount.usage` |
| `journal.py` | Diagnostic journal (in `<data>\jurnal\`), crash capture, exported report | `Journal`, `Journal.start_run`, `Journal.end_run`, `Journal.export`, `clean`, `SECRETS` |
| `knowledge.py` | Figures, pages, quiz for the UI | `Knowledge`, `Knowledge.page`, `Knowledge.passages`, `Knowledge.related`, `Knowledge.beside`, `parse_questions`, `category` |
| `library.py` | Cursuri: contents, search, saved place and highlights | `Library`, `Library.state`, `Library.update`, `Library.put_mark`, `Library.drop_mark`, `Library.search` |
| `python_kb.py` | The bundled `python.exe`: runs only `tools/kb.py` | `main` |
| `build.ps1` | Builds the EXE: checks CLI signatures, PyInstaller twice, `pack.py`, `csc.exe` ([build](build/README.md)) | |
| `pack.py` | Copies courses and both CLIs, zips the payload | `course_files` |
| `make_icon.py` | Draws `web/icon.png` and the `.ico` (Pillow) | |
| `launcher/Launcher.cs` | The single-file EXE; also writes `jurnal\lansator.txt` | `Unpack`, `RemoveOld` |
| `test.ps1` | Runs the tests | |
| `requirements.txt` | Pinned build dependencies | |
| `web/index.html` | All screens, as hidden sections | |
| `web/app.js` | Page logic | `randeaza`, `oSinguraData`, `porneste`, `conecteaza`, `schimba`, `intra`, `nou`, `trimite`, `deseneazaModel`, `alegeModel`, `tema`, `deseneazaChestionar`, `intreabaAsistentul`, `meniuCtx`, `salveazaJurnal`, `anuntaCadere`, `redimensionabil`, `lista`, `deseneazaLista`, `consum`, `alerteaza` |
| `web/cursuri.js` | The course reader | `citeste`, `raft`, `pozitie`, `unitati`, `puneInsemnari`, `pop`, `marime`, `fila`, `cautare`, `noteaza` |
| `web/style.css` | Light and dark themes | |
| `web/vendor/` | Offline marked, DOMPurify, KaTeX | |
| `tests/` | See [testing](testing/README.md) | |

## cunostinte/

| Path | Role |
|---|---|
| `AGENTS.md` | Instructions of the assistant: the only place that shapes answers |
| `INDEX.md`, `kb/` | Curated tree of the courses (generated and curated, see its maintenance guide) |
| `tools/kb.py` | Search used by the assistant (works in a read-only sandbox); prints the figures beside each passage (`leaf_figures`, `figures_about`) |
| `tools/README.md` | Maintenance of the knowledge base |
| `AR-*`, `Savannah/`, `Completari-examen-ULM/` | Original sources and figures |
| `Chestionare-neoficiale-aerodrombarza/` | Unofficial questions, not in `kb/` |
