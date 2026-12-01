# Adding a subscription or provider

Check first that the provider allows its login in third-party apps (see [claude-subscription.md](claude-subscription.md)).

1. **Account** — a class like `ChatGPT` in `app/chatgpt.py` with the [common contract](README.md#common-contract). Secrets through `dpapi`.
2. **Questions** — keep `copilot.exe`: it accepts OpenAI, Azure, Anthropic and Google style endpoints through `COPILOT_PROVIDER_*` (`copilot help providers-env`). Return those variables from something like `Relay.env` and pass them as `extra` to `Agent.chat`. A relay is needed only if the token expires or requests must be adapted; otherwise the variables are enough.
3. **`app/main.py`** — `PROVIDERS`; create the object in `App._load`; `App.active`; `App.api_conectare`; a `model_<name>` default in `settings` and key in `App.api_setari`; the branch in `App.chat`.
4. **Errors** — messages and kinds in `app/copilot_runtime.py`, selected in `friendly`.
5. **Page** — button in `#pas-start`, option in `#s-furnizor` (`app/web/index.html`); `NUME`, `conecteaza`, `cheieModel` (`app/web/app.js`).
6. **Build** — `--hidden-import` in `app/build.ps1` for each new module (imports happen inside functions).
7. **Tests** — copy the pattern of `app/tests/test_chatgpt.py`: a scripted server, plus the real CLI behind it.
8. **Docs** — a leaf here, rows in [code-map.md](../code-map.md).
