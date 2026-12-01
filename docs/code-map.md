# Code map

## app/

| File | Role | Main names |
|---|---|---|
| `main.py` | Server, API, conversations, window, start | `App`, `Handler`, `settings`, `set_settings`, `conv_path`, `show_window`, `already_running`, `has_webview2`, `main` |
| `agent.py` | Runs the CLI once per question | `Agent.chat`, `Turn.feed`, `cli_command`, `activity` |
| `copilot_runtime.py` | CLI environment, Romanian errors | `environment`, `kind`, `chatgpt_kind`, `friendly` |
| `auth.py` | GitHub sign-in, status, models, sign-out | `Account` |
| `chatgpt.py` | ChatGPT sign-in, tokens, models, sign-out | `ChatGPT`, `check_id_token`, `dpapi`, `http`, `api_error` |
| `chatgpt_relay.py` | Local model provider for the CLI | `Relay.env`, `Relay.open`, `adapt` |
| `knowledge.py` | Figures, pages, quiz for the UI | `Knowledge`, `parse_questions` |
| `library.py` | Cursuri: contents, search, saved place and highlights | `Library` |
| `python_kb.py` | The bundled `python.exe`: runs only `tools/kb.py` | `main` |
| `build.ps1` | Builds the EXE | |
| `pack.py` | Copies courses and CLI, zips the payload | `course_files` |
| `make_icon.py` | Draws the icon | |
| `launcher/Launcher.cs` | The single-file EXE | `Unpack`, `RemoveOld` |
| `test.ps1` | Runs the tests | |
| `requirements.txt` | Pinned build dependencies | |
| `web/index.html` | All screens, as hidden sections | |
| `web/app.js` | Page logic | `randeaza`, `porneste`, `conecteaza`, `schimba`, `intra`, `trimite`, `deseneazaChestionar` |
| `web/cursuri.js` | The course reader | `citeste`, `raft`, `pozitie`, `unitati`, `puneInsemnari`, `pop` |
| `web/style.css` | Light and dark themes | |
| `web/vendor/` | Offline marked, DOMPurify, KaTeX | |
| `tests/` | See [testing](testing/README.md) | |

## cunostinte/

| Path | Role |
|---|---|
| `AGENTS.md` | Instructions of the assistant: the only place that shapes answers |
| `INDEX.md`, `kb/` | Curated tree of the courses (generated and curated, see its maintenance guide) |
| `tools/kb.py` | Search used by the assistant; prints the figures beside each passage (`leaf_figures`, `figures_about`) |
| `tools/README.md` | Maintenance of the knowledge base |
| `AR-*`, `Savannah/`, `Completari-examen-ULM/` | Original sources and figures |
| `Chestionare-neoficiale-aerodrombarza/` | Unofficial questions, not in `kb/` |
