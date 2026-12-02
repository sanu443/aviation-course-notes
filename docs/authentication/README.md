# Authentication

Two subscriptions can answer; the user picks one at sign-in or in the account menu („Abonament"). Both may be signed in at once; setting `furnizor` (`github` or `chatgpt`) says which is active. `App.active` returns its account object.

| Page | Read it for |
|---|---|
| [github-copilot.md](github-copilot.md) | Browser and code sign-in, company `*.ghe.com`, sharing with the installed CLI |
| [chatgpt.md](chatgpt.md) | ChatGPT plan through `codex.exe login`, account file, models |
| [claude-subscription.md](claude-subscription.md) | Why there is no Claude sign-in, and how it could be added |
| [adding-a-provider.md](adding-a-provider.md) | Interface to implement, places to change |

## Common contract

`Account` and `CodexAccount` have the same async methods, run from server threads through `call(coro, timeout)`: `status`, `models`, `begin_login`, `cancel_login`, `logout`, `restart`, `forget_session`, plus `answer_consent` and the attribute `login`.

`login['stare']`: `nimic` → `pornire` → `browser` (has `url`) or `cod` (has `url`, `cod`) → `acord` (GitHub only) → `verificare` → `gata` or `eroare` (has `mesaj`, `detalii`). The page polls it through `/api/conectare_stare`.

## Where secrets live

| Secret | Place |
|---|---|
| GitHub token | Windows Credential Manager, written by `copilot.exe` |
| GitHub account name | `%LOCALAPPDATA%\AsistentPPL\copilot\config.json` |
| ChatGPT tokens | `%LOCALAPPDATA%\AsistentPPL\codex\auth.json`, written by `codex.exe` |

No request to a model is made while signing in. The page never receives a token.
