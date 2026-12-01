# GitHub Copilot (`app/auth.py`)

Uses the Copilot SDK (`microsoft-copilot-sdk`) over the same `copilot.exe` that answers, so both see one account. `Account` runs an asyncio loop in its own thread.

## Sign-in

`begin_login(host, method, open_url)` → `_login` → `_follow` → `_verify`.

- `method`: `web` (browser returns to the app) or `cod` (device code).
- `host`: `github.com` or a company's `firma.ghe.com`. Self-hosted GitHub Enterprise Server is not supported. A build made with `-GitHubHost` accepts only that address (`gazda_fixa`).
- `_follow` does each step the CLI asks for. `prompt=select_account` is added so GitHub does not silently take the account open in the browser. Several accounts → refused, never chosen for the user.
- `acord`: Credential Manager unavailable; the user is asked before saving in a file.
- `_verify` restarts the client, checks the account was saved, lists models. No Copilot access (`NO_ACCESS` kinds) → signs out and explains; other errors keep the account.

## Status and sign-out

- `status` retries once with a fresh helper process (sleep, antivirus).
- `logout` signs out of every account saved by the app. If the CLI installed on the computer uses the same account, only the app's `config.json` is cleaned and the shared token stays (`_shared_with_cli`, `_forget_account`).

## Isolation

`environment` in `app/copilot_runtime.py` removes GitHub tokens, every `COPILOT_*` variable, PATH and Python variables, and sets `COPILOT_HOME` to the app's folder. `--cont-local` (development) keeps this computer's account and settings.

The organization must allow the „Copilot CLI" policy. Error texts: `MESSAGES` and `kind`.
