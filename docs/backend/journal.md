# Diagnostic journal (`app/journal.py`)

Written for an agent to read. `%LOCALAPPDATA%\AsistentPPL\jurnal\jurnal.jsonl`: one JSON object per line, rotated at 1 MB to `jurnal.jsonl.vechi`. (older versions kept it in the data folder itself; `Journal.__init__` moves it). In the code: `log('event', field=…)` (`Journal`); `log('free text')` becomes event `nota`.

Every line has `t` (local time), `run` (one id per start of the program), `n` (order within the run), `ev`. Strings are cut at 2000 characters and anything token-like is replaced (`SECRETS`, `clean`); questions are kept only as their first 300 characters, answers not at all.

## Getting it from a user

Account menu → „Salvează Log-ul" (tooltip „Pentru debug"; also on the sign-in screen, on a start error and under a failed answer). `App.api_jurnal_export` writes `Asistent-jurnal-<date>.txt` on the Desktop (`desktop`), shows it in Explorer and gives the text to the page („Copiază textul"). The file = a header, one line `stare_acum` (`App.state`: settings, both accounts, course check, window), then, if they exist, one line `{"ev":"fisier","nume":…,"text":…}` for `cadere-python.vechi.txt` (the last Python crash) and `lansator.txt` (written by the launcher, `app/launcher/Launcher.cs`), then the newest events (`EXPORT_BYTES`). The menu item „Folderul cu log-uri" (`#b-jurnal-folder`, `api_jurnal_folder`) opens the `jurnal\` folder in Explorer for whoever maintains the app.

## Events

| `ev` | When | Fields worth reading |
|---|---|---|
| `pornire` | program start | `program` (version folder), `windows`, `folder_cursuri` |
| `pornit` / `pornire_esuata` | modules loaded / not | `traceback` |
| `verificare_cursuri` | `App.check_kb`, at start | `ok`; `agents_md`, `fisiere_md_kb` (0 = course folder missing); `python`, `copilot_exe`, `codex_exe` (false = file missing); `cautare_cod`, `cautare_gaseste`, `cautare_stderr` |
| `fereastra` / `fereastra_esuata` | window shown | `fel`: `webview2`, `edge`, `browser` |
| `cont` | account status changed | `furnizor`, `conectat`, `cont` |
| `cont_eroare` | status could not be read | `eroare`, `traceback` |
| `conectare` | sign-in started | `furnizor`, `metoda` |
| `conectare_stare` | sign-in step changed | `stare`, `mesaj`, `detalii` |
| `conectare_eroare`, `nota` | details from the account modules | text |
| `modele_eroare` | `codex debug models` failed; the saved list is used | `cod`, `stderr` or `eroare` |
| `consum` | the ChatGPT plan's usage changed | `plan`, `blocat`, `5h` and `saptamana` (percent used) |
| `consum_eroare` | the usage could not be read (`codex app-server`) | `eroare` |
| `deconectare`, `setari` | user actions | changed values |
| `intrebare` | question received | `conv`, `furnizor`, `model`, `text`, `mesaje` |
| `cli_pornit` | Copilot or Codex started | `cli`, `program`, `argumente`, `sesiune_cunoscuta` |
| `comanda` | the assistant ran something in the course folder | Codex: `comanda`, `cod`, `caractere`, `iesire` if it failed. Copilot: `unealta`, `argumente` |
| `comanda_esuata` | Copilot tool failed | `rezultat` |
| `cli_eroare` | error event of the CLI | `mesaj`; Codex retries („Reconnecting") appear here too |
| `cli_oprit` | CLI ended | `cod`, `comenzi`, `eveniment_final`, `stderr`, `consum` |
| `raspuns` | answer sent | `ms`, `caractere`, `surse` (addresses cited), `oprit` |
| `eroare` | question failed | `fel` (kind), `mesaj` (shown to the user), `detalii`, `traceback` |
| `pagina_eroare` | script error in the page | `mesaj`, `unde` |
| `cerere_esuata` | an API call raised | `cale`, `traceback` |
| `conversatie_deteriorata` | a saved conversation could not be read when it was opened (`load_conv`) | `fisier`, `mutat` (the `.json.deteriorat-<time>` file it was moved to) |
| `conversatie_ilizibila` | the conversation list met an unreadable file (once per file) | `fisier` |
| `copie_conversatii`, `copie_conversatii_esuata` | the daily zip of the conversations, at start | `fisier`; `eroare` |
| `export`, `export_esuat`, `inchidere` | | |

## Reading a report

1. `stare_acum`: is `cursuri.ok` true, is the active account `conectat`, which `furnizor`?
2. Find the last `eroare` (or the `raspuns` the user complains about) and read back to its `intrebare` with the same `conv`.
3. Typical causes:

| Seen | Cause |
|---|---|
| `verificare_cursuri.ok` false, `cautare_stderr` set | course folder or bundled `python` damaged: rebuild or reinstall |
| `comanda` with `cod` ≠ 0, or `rejected: blocked by policy` in `cli_oprit.stderr` | the assistant could not read the courses (Codex sandbox, see [codex-cli.md](../agent/codex-cli.md)) |
| `raspuns` with `comenzi` 0 and empty `surse` | the model answered without searching: instructions in `cunostinte/AGENTS.md` |
| `eroare.fel` `expirat`, `cota`, `plan`, `licenta`, `politica` | account side: the message already tells the user what to do |
| `eroare.fel` `retea`, many `cli_eroare` „Reconnecting" | network, proxy or VPN |
| `eroare.fel` `alta` | unknown text in `detalii`: add it to `kind` or `chatgpt_kind` in `app/copilot_runtime.py` |
| `fereastra_esuata`, `pagina_eroare` | window or page problem, not the assistant |

Crashes, unexpected endings and the notice at the next start: [crashes.md](crashes.md).
