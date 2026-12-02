# Claude subscription: not offered

**Not implemented.** No file in `app/` (Python, JavaScript, build scripts) refers to Claude or Anthropic; checked 2026-12-02. The only place the word appears in code is `.claude` in the list of folders `pack.py` does not ship.

There is no code for it. Checked on 2026-12-01 at `https://code.claude.com/docs/en/legal-and-compliance`:

> "Anthropic does not permit third-party developers to offer Claude.ai login into their own applications, or to route requests through Free, Pro, Max, or Ultra plan credentials on behalf of their users."

So a „Continue with Claude" button like the ChatGPT one is forbidden, however it is built; Anthropic says it may enforce this without notice, which can cost users their accounts.

## What is allowed

| Way | Needs | Notes |
|---|---|---|
| Claude models through GitHub Copilot | nothing new | Already available where the Copilot plan offers them: account menu → Model |
| The user's own, unmodified Claude Code, signed in by the user in Claude's own flow | Claude Code installed | The owner does not want it installed for this app. In a terminal it already works: start it in `cunostinte/` |
| Anthropic API key | pay per use, not a subscription | Copilot CLI accepts it as provider type `anthropic` (`copilot help providers-env`) |
| Approval from Anthropic | contact sales | Then follow [adding-a-provider.md](adding-a-provider.md) |

Shipping Claude Code inside the EXE needs Anthropic's Commercial Terms (same page, "Can customers offer Claude Code in their products?").
