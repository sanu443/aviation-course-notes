# Build

    powershell -ExecutionPolicy Bypass -File app\build.ps1 [-GitHubHost firma.ghe.com] [-CopilotExe path] [-CodexExe path]

Result: `app\dist\Asistent-Aeroclubul-Romaniei.exe` (about 370 MB, Windows 10/11 x64, nothing to install). Needs Python 3.11+, Copilot CLI and internet on the build computer; Codex CLI is downloaded once. Close the app before building.

| Step | What |
|---|---|
| 1 | Checks the signature of `copilot.exe` (GitHub or Microsoft). Downloads Codex CLI of the pinned version (parameter `CodexVersion`) from OpenAI's GitHub releases into `app\.runtime\codex` if it is not there, and checks the signatures (OpenAI) of `codex.exe` and `codex-code-mode-host.exe` |
| 2 | `.venv` from `requirements.txt`; icon |
| 3 | PyInstaller: `AsistentPPL` (window program). Modules imported inside functions need `--hidden-import` |
| 4 | PyInstaller: `python.exe` from `python_kb.py` |
| 5 | `pack.py`: adds `cunostinte\`, `copilot\copilot.exe` and `codex\codex.exe` with `codex-code-mode-host.exe` (ChatGPT models run every command through it; without it they answer without reading the courses; the rest of the release is not needed), writes `config.json`, zips `payload.zip`; version = `2.1-` + content hash |
| 6 | `csc.exe` (part of Windows) compiles `launcher/Launcher.cs` with the payload inside |

## Launcher

Unpacks once per version to `%LOCALAPPDATA%\AsistentPPL\program\<version>` (`complet.txt` marks success), starts `AsistentPPL.exe`, removes old versions. Conversations and sign-in are kept. Paths in the payload are limited to 170 characters (Windows limit).

## When to rebuild

After any change in `app/` or `cunostinte/`, or for a newer Copilot CLI or Codex CLI (they never update themselves in the app; for Codex change `CodexVersion` and rerun `test_codex.py`, which checks the sandbox with the real binary). `python_kb.py` lists the standard modules used by `tools/kb.py`: a new import there must be added to both `python_kb.py` and `knowledge.py`.

## Files of the build

| File | What it does |
|---|---|
| `build.ps1` | Parameters `GitHubHost`, `CopilotExe`, `CodexExe`, `CodexVersion` (pinned, currently 0.173.0). Checks the Authenticode signature of each CLI file (`copilot.exe`: GitHub or Microsoft; Codex files: OpenAI) and stops if it is not valid. `GitHubHost` must look like `firma.ghe.com`; it is written to `config.json` as `gazda`. PyInstaller gets `--hidden-import` for `agent`, `auth`, `codex_account`, `codex_agent`, `codex_runtime`, `journal`, `copilot_runtime`, `knowledge`, `library`: a new module imported inside a function must be added there |
| `pack.py` | Arguments: course folder, output folder, `copilot.exe`, work folder, `codex.exe`, host. `course_files` copies everything except `.git`, `__pycache__`, `.claude` and `.gitignore`. Writes `payload.zip` (images stored, the rest deflated, fixed file dates, so the same content gives the same hash) and `version.txt` |
| `python_kb.py` | Becomes `python\python.exe`. It ignores leading `-u -B -X utf8`, answers `--version`, and runs only `tools/kb.py` of the `cunostinte` folder next to its own folder, otherwise prints a Romanian refusal and exits 2. Not a Python: no `-c`, no `-m`, no other script |
| `make_icon.py` | Draws `web/icon.png` (256 px, the window icon) and, given a path, the multi-size `.ico` used by the EXE. Needs Pillow |
| `launcher/Launcher.cs` | Embedded `payload.zip` and `version.txt`; compiled by `csc.exe` with the icon |

Not implemented: no installer, no code signing of the EXE, no automatic update of the app or of either CLI, no build for 32-bit or other systems.
