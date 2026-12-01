# ChatGPT plan (`app/chatgpt.py`)

OpenAI's documented "Sign in with ChatGPT" for local apps. Nothing to install (no Codex), no API key, no client secret. The user signs in on OpenAI's own page, as on chatgpt.com (Google, Microsoft, Apple, e-mail).

Spec (append `.md` to a page for Markdown): `https://developers.openai.com/siwc/token-sharing-open-source` with pages `sign-in`, `profiles-and-sessions`, `models-and-inference`, `token-reference`, `errors-and-recovery`, `preview-limitations`. Read on 2026-12-01; it is a preview and may change.

**Who may use it:** OpenAI allows "open-source tools and personal projects that run locally". A paid, remotely hosted or other private app needs approval first (`https://openai.com/form/sign-in-with-chatgpt-interest/`). Check this before giving the EXE to other people while the source is not open.

**Status:** tested against a scripted OpenAI and the real `copilot.exe`. A sign-in with a real ChatGPT account has not been made yet.

## Sign-in

`begin_login` → thread `_login` → `_authorize` → `_exchange`.

1. A listener opens on `http://127.0.0.1:<random>/auth/callback` (the path must never change; the port may; never `localhost`).
2. Browser opens `auth.openai.com/api/accounts/authorize`: `client_id=dynamic_agent_client` the first time, then the issued id; `ext_agent_host_id` (one UUID per installation, `host_id`); PKCE S256, fresh `state` and `nonce`; scopes in `SCOPES`; `agent_name_hint` only the first time.
3. The answer with the right `state` gives `code` and the issued `client_id` (`oaiapp_…`). A different id than the saved one is refused.
4. `_exchange` gets the tokens; `check_id_token` verifies signature (RS256, OpenAI's JWKS), issuer, audience, expiry and nonce with the standard library.
5. Without scope `chatgpt.tokens.use.direct` the user did not allow plan usage: error, `fara_plan` is saved, and the next attempt sends `prompt=consent`.

## Tokens

- Access token one hour, refresh token 30 days and replaced at every refresh. `token` refreshes under a lock; `token(renew=True)` after a 401.
- Codes in `DEAD` clear the tokens but keep the registration. Network or 5xx errors keep everything.
- `logout` revokes, then forgets the registration, so another ChatGPT account can be used. If revocation failed (logged), access can be removed in ChatGPT → Settings → Security and login.

## Models and errors

`models` = `GET /v1/models`, entries with `visibility == "list"`; `slug` is the id. There is no automatic model with this provider: „Implicit" = the first listed (`App.chatgpt_model`). Errors: `chatgpt_kind` and `CHATGPT_MESSAGES`.

Questions go through the [relay](../agent/chatgpt-relay.md).

## Required by OpenAI's UI guidelines

Button „Continuă cu ChatGPT"; a one-time notice after the first sign-in (`primaData` in `app/web/app.js`); „Se folosește planul ChatGPT · Gestionează consumul" under the question box, linking to `https://chatgpt.com/settings/usage`.
