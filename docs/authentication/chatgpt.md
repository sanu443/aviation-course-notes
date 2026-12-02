# ChatGPT plan (`app/codex_account.py`)

Sign-in is done by Codex CLI itself (`codex login`), the way OpenAI supports ChatGPT plans in an agent on the user's computer. `codex.exe` is inside the EXE; the user installs nothing. The user signs in on OpenAI's own page, as on chatgpt.com (Google, Microsoft, Apple, e-mail).

**Status:** tested with a scripted Codex (`fake_codex.py`) and with the real `codex.exe` behind a scripted model. On 2026-12-02 five real questions (four exam, one course) were answered correctly with `gpt-6-luna`, each after running `tools/kb.py`; before that, one real question was answered through `CodexAgent` with a ChatGPT account already signed in on the development computer (`--cont-local` style); a sign-in was not completed inside the app.

Checked by hand on 2026-12-02 with the real `codex.exe`: the sign-in is the OAuth authorization code flow with PKCE (S256) at `https://auth.openai.com/oauth/authorize`, with a random `state` and `redirect_uri` `http://127.0.0.1:1455/auth/callback`; the listener is bound to `127.0.0.1` only; a forged callback got 400 „State mismatch" and nothing was saved. With port 1455 busy, Codex itself used 1457, so the app's port-busy message is now a rare fallback. Repeated real `codex login` starts open the user's browser and OpenAI answered „Too many requests"; therefore the tests never start a real sign-in (`test_robustness.py` runs only commands that open no browser).

## Sign-in

`begin_login` → thread `_login`:

1. Starts `codex.exe login` with the app's `CODEX_HOME`. Codex opens the browser and listens on `127.0.0.1:1455` (fixed port: two sign-ins at once on one computer do not work; the error says so).
2. The first `https://auth.openai.com/…` line of its output becomes `login = {stare: 'browser', url}`, so the page can reopen it (`#b-deschide`).
3. Codex exits with 0 and `auth.json` has tokens → `gata`. Otherwise `eroare` with Codex's last lines in `detalii`. `LOGIN_LIMIT` (15 minutes) kills a forgotten attempt.

`cancel_login` kills the process. There is no code sign-in in the app (`codex login --device-auth` exists if ever needed).

## Account, models, sign-out

- `status`: tokens present in `<CODEX_HOME>\auth.json`; the e-mail shown is read from the ID token, not verified (display only). Codex refreshes tokens itself during questions.
- `models`: entries with `visibility == "list"` of `codex debug models`, which fetches the account's list without a question or tokens (and saves it as `<CODEX_HOME>\models_cache.json`). If it fails (journal `modele_eroare`), the saved file; with neither only „Implicit" is offered (= no `-m`, Codex's default). The page asks right after sign-in, before any question, so reading only the saved file left the list empty. The first listed model whose id matches `ECONOMIC` (Luna) gets `recomandat`.
- Default model: the setting `model_chatgpt` starts as `gpt-6-luna`; if the account does not list it, the page takes the `recomandat` model, then `auto`. Why not `auto`: [codex-cli.md](../agent/codex-cli.md#what-a-question-costs-lean).
- `logout`: `codex logout` (removes `auth.json`). Not run with `--cont-local`, where the account belongs to the Codex installed on the computer.
- `forget_session`: deletes the session file of a deleted conversation.

Tokens are in a plain file in the user's profile, as with any Codex installation; the page never receives them and the journal removes anything token-like (`SECRETS` in `app/journal.py`).

## Security

- `SETTINGS` in `app/codex_runtime.py` pass `forced_login_method="chatgpt"` (an API key is refused, only a ChatGPT sign-in is accepted) and `cli_auth_credentials_store="file"` (tokens always in `<CODEX_HOME>\auth.json`, which `CodexAccount._status` reads; the default `auto` could use the Windows credential store, invisible to the app). Both are documented options of OpenAI's Codex authentication page (https://learn.chatgpt.com/docs/auth, formerly developers.openai.com/codex/auth), which also says to treat `auth.json` like a password; here it lies only in the app's own `CODEX_HOME` in the user's profile.
- Browser sign-in is that page's default; the device-code flow (`codex login --device-auth`, beta) is not used.
- Not done by the app: no encryption of `auth.json` beyond Windows file permissions; `keyring` storage is not used.

Errors: `chatgpt_kind` and `CHATGPT_MESSAGES` in `app/copilot_runtime.py`. Questions: [codex-cli.md](../agent/codex-cli.md).

## In the page

Button „Conectare cu ChatGPT"; a one-time notice after the first sign-in (`primaData` in `app/web/app.js`); under the question box the plan's usage (`#consum`) and „Gestionează consumul", linking to `https://chatgpt.com/settings/usage`.

## The plan's usage (`CodexAccount.usage`)

ChatGPT counts Codex use in two windows, 5 hours and one week (there is no monthly figure); they are shared with any other Codex use of the same account. `usage` starts `codex app-server` and sends `initialize` and `account/rateLimits/read`: an account request, no question, no tokens. The result `{plan, blocat, ferestre: [{fel, procent, resetare}]}` is reused for `USAGE_TTL` seconds; the page asks again after each answer (`nou`) and every 5 minutes. If it cannot be read: `None`, journal `consum_eroare`, and the page keeps the plain text. Meter and alerts: [screens.md](../ui/screens.md).
