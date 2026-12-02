# Adding a subscription or provider

Check first that the provider allows its login in third-party apps (see [claude-subscription.md](claude-subscription.md)).

1. **Account** — a class like `CodexAccount` in `app/codex_account.py` with the [common contract](README.md#common-contract).
2. **Questions** — a class with `chat(conv, question, model, emit, stopped)` and `kill_all`, like `CodexAgent`; `run_cli` and `with_history` of `app/agent.py` do the common part. If the provider has no agent CLI of its own, `copilot.exe` accepts OpenAI, Azure, Anthropic and Google style endpoints through `COPILOT_PROVIDER_*` (`copilot help providers-env`).
3. **`app/main.py`** — `PROVIDERS`; create the object in `App._load`; `App.active`; `App.api_conectare`; a `model_<name>` default in `settings` and key in `App.api_setari`; the branch in `App.chat`.
4. **Errors** — messages and kinds in `app/copilot_runtime.py`, selected in `friendly`.
5. **Page** — button in `#pas-start`, option in `#s-furnizor` (`app/web/index.html`); `NUME`, `conecteaza`, `cheieModel` (`app/web/app.js`).
6. **Build** — `--hidden-import` in `app/build.ps1` for each new module (imports happen inside functions).
7. **Tests** — copy the pattern of `app/tests/test_codex.py`: a scripted CLI, plus the real CLI behind a scripted model.
8. **Docs** — a leaf here, rows in [code-map.md](../code-map.md).
