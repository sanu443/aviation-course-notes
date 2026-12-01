# Build

    powershell -ExecutionPolicy Bypass -File app\build.ps1 [-GitHubHost firma.ghe.com] [-CopilotExe path]

Result: `app\dist\Asistent-Aeroclubul-Romaniei.exe` (about 225 MB, Windows 10/11 x64, nothing to install). Needs Python 3.11+, Copilot CLI and internet on the build computer. Close the app before building.

| Step | What |
|---|---|
| 1 | Checks the signature of `copilot.exe` (GitHub or Microsoft) |
| 2 | `.venv` from `requirements.txt`; icon |
| 3 | PyInstaller: `AsistentPPL` (window program). Modules imported inside functions need `--hidden-import` |
| 4 | PyInstaller: `python.exe` from `python_kb.py` |
| 5 | `pack.py`: adds `cunostinte\` and `copilot\copilot.exe`, writes `config.json`, zips `payload.zip`; version = `2.0-` + content hash |
| 6 | `csc.exe` (part of Windows) compiles `launcher/Launcher.cs` with the payload inside |

## Launcher

Unpacks once per version to `%LOCALAPPDATA%\AsistentPPL\program\<version>` (`complet.txt` marks success), starts `AsistentPPL.exe`, removes old versions. Conversations and sign-in are kept. Paths in the payload are limited to 170 characters (Windows limit).

## When to rebuild

After any change in `app/` or `cunostinte/`, or for a newer Copilot CLI (it never updates itself in the app). `python_kb.py` lists the standard modules used by `tools/kb.py`: a new import there must be added to both `python_kb.py` and `knowledge.py`.
