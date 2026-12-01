# Knowledge base (`cunostinte/`)

Documented inside itself, in Romanian; not repeated here.

| You want to… | Read |
|---|---|
| Answer a course question | `cunostinte/AGENTS.md` only |
| See which courses exist | `cunostinte/INDEX.md` |
| Maintain: new course, curation, checks | `cunostinte/tools/README.md`, then `cunostinte/tools/CURATION_GUIDE.md` |

Tree for an answer: `AGENTS.md` → `INDEX.md` → `kb/<course>/INDEX.md` → `kb/<course>/<chapter>/INDEX.md` → one page. An address `met/10/02` = course / chapter / page. The search `python tools/kb.py ask "…"` jumps straight to facts and passages with their address.

## Asking from a terminal

Run any agent in the folder: `cd cunostinte`, then `copilot` (or `claude`, `codex`). It finds that folder's instructions, index and search, as in the app. The app's source is outside the working folder: Copilot CLI refuses to read it without the user's approval (tested).

Agents also load a parent `AGENTS.md` when both are in one git repository. The root file starts with a line telling them to ignore it. To hide the parent completely use `intreaba.cmd` in the root (sets `GIT_CEILING_DIRECTORIES`): tested, the CLI then loads only the course instructions. Claude Code walks parent folders itself; `cunostinte/.claude/settings.local.json` excludes the root files on this computer (not shipped).

## How the app uses it

- `pack.py` copies the whole folder byte for byte into the EXE (not `.git`, `.claude`, `__pycache__`, `.gitignore`). Every file added here ships and is visible to the model.
- `agent.py` uses it as working directory; `knowledge.py` imports `tools/kb.py` for pages, figures and quiz.

## Rules

- Links between `kb/` and the `AR-*` figure folders are relative: keep them side by side.
- After a change in `kb/`: from `cunostinte/` run `python tools/build_indexes.py`, `python tools/eval.py`, `python tools/check_kb.py`, then rebuild the EXE.
- Last check after moving to this folder (2026-12-01): all files identical, 0 problems, hit@6 = 99 %, beginner 133/135.
