# Crashes and unexpected endings (`app/journal.py`)

Part of the [journal](journal.md). Also: [saved data](data-and-window.md#durability).

## If the app crashes or cannot start

`Journal.start_run` (called by `main`; `end_run` on a normal exit) arms the capture. Files in `<data>\jurnal\`:

| File | Content |
|---|---|
| `rulare.json` | Marker: `run`, `t`, `pid`, `program`. Exists only while the program runs; found at start = the last run did not end normally |
| `cadere-python.txt` | `faulthandler` output: the stack of every thread if Python itself crashes (access violation, stack overflow). An empty file is removed at a normal end |
| `cadere-python.vechi.txt` | The previous run's `cadere-python.txt`, renamed at the next start |
| `lansator.txt` | Written by the launcher (`app/launcher/Launcher.cs`), not by Python |

Python-level exceptions: `sys.excepthook` and `threading.excepthook` write `exceptie_neprinsa` (`fir`, `eroare`, `traceback`).

At the next start `inchidere_neasteptata` (or `cadere_nativa`) is journaled and `Journal.previous` is set. `api_stare` then answers `cadere: true` and the page shows the dialog `#cadere` („Aplicația nu s-a închis normal data trecută": conversations are kept; „Nu acum" or „Salvează Log-ul"). Either answer posts `cadere_vazuta`, so the notice appears once. The report (`export`) carries the crash file and `lansator.txt`.

Reading it: `inchidere_neasteptata` with no `cadere_python` and no `exceptie_neprinsa` before it means the process was killed from outside or the computer lost power (conversations are safe, see [data-and-window.md](data-and-window.md#durability)); with `cadere_python`, read the stack of the thread that died.

## When Python cannot report: the launcher (`app/launcher/Launcher.cs`)

After starting `AsistentPPL.exe` the launcher starts a hidden copy of itself, `--paza <pid>`, and returns at once. The watchdog waits for that process; an exit code other than 0 (crash, killed, failed start) adds a line to `lansator.txt` and asks „Salvați raportul de diagnostic pe Desktop?". A failed unpack or start does the same. `Asistent-Aeroclubul-Romaniei.exe --jurnal` only writes the report (for support by phone). The launcher's report: the same header, a line `{"ev":"lansator","cod":…}`, the crash files and `lansator.txt` as `fisier` lines, then the newest 400 KB of `jurnal.jsonl`. Tests: `ASISTENT_FARA_DIALOG` skips the question, `ASISTENT_EXPORT` replaces the Desktop.

Not done: the app never sends a crash report by itself, the user sends the file. A hard kill leaves nothing to journal at that moment; it is noticed only at the next start.

## Events

| `ev` | When | Fields |
|---|---|---|
| `exceptie_neprinsa` | an exception no code caught, in any thread | `fir` (thread), `eroare`, `traceback` |
| `inchidere_neasteptata` | at start: the last run did not end normally (crash, power cut, killed) | `run`, `pornit` (its start time), `cadere_python` (text of `cadere-python.txt`, if any) |
| `cadere_nativa` | at start: Python's crash file exists but no marker | `text` |
