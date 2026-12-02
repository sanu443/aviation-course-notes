# Knowledge base (`cunostinte/`)

Documented inside itself, in Romanian; not repeated here.

| You want to… | Read |
|---|---|
| Answer a course question | `cunostinte/AGENTS.md` only |
| See which courses exist | `cunostinte/INDEX.md` |
| Maintain: new course, curation, checks | `cunostinte/tools/README.md`, then `cunostinte/tools/CURATION_GUIDE.md` |

Tree for an answer: `AGENTS.md` → `INDEX.md` → `kb/<course>/INDEX.md` → `kb/<course>/<chapter>/INDEX.md` → one page. An address `met/10/02` = course / chapter / page. The search `python tools/kb.py ask "…"` jumps straight to facts and passages with their address.

## Asking from a terminal

Run any agent in the folder: `cd cunostinte`, then `copilot` (or `claude`, `codex`). It finds that folder's instructions, index and search, as in the app (which runs `copilot` or `codex` there). The app's source is outside the working folder: Copilot CLI refuses to read it without the user's approval (tested).

Agents also load a parent `AGENTS.md` when both are in one git repository. The root file starts with a line telling them to ignore it. To hide the parent completely use `intreaba.cmd` in the root (sets `GIT_CEILING_DIRECTORIES`): tested, the CLI then loads only the course instructions. Claude Code walks parent folders itself; `cunostinte/.claude/settings.local.json` excludes the root files on this computer (not shipped).

## How the app uses it

- `pack.py` copies the whole folder byte for byte into the EXE (not `.git`, `.claude`, `__pycache__`, `.gitignore`). Every file added here ships and is visible to the model.
- `agent.py` uses it as working directory; `knowledge.py` imports `tools/kb.py` for pages, figures and quiz.

## Rules

- Links between `kb/` and the `AR-*` figure folders are relative: keep them side by side.
- After a change in `kb/`: from `cunostinte/` run `python tools/build_indexes.py`, `python tools/eval.py`, `python tools/check_kb.py`, then rebuild the EXE.
- Last check after moving to this folder (2026-12-01): all files identical, 0 problems, hit@6 = 99 %, beginner 133/135.

## What `app/knowledge.py` takes from the folder

`Knowledge(root)` puts `cunostinte/tools` on `sys.path` and imports `kb` (`COURSES`, `SLUGS`, `manifest`, `leaf_path`, `leaf_title`, `resolve`, `tokens`, `word_weight`, `leaf_figures`, `load`). It never calls the model and never writes in the folder. At start it:

- scans every `kb/` page for images (`_scan_figures`): id = first 8 hex of the file name, the emblem `935eed7a` (`LOGO`) skipped; caption = the „Fig …" line after the picture;
- reads the official questions from `kb/chest/0[1-9]-*/[0-9]*.md` and the unofficial ones from `Chestionare-neoficiale-aerodrombarza/intrebari-noi.md` (`_questions`, `parse_questions`; see [quiz](../ui/quiz.md)).

Methods used by the page: `page` (a page for the panel and the reader: generated image descriptions, the `🧭` navigation line and `> Sursă:` lines removed, links between files turned into plain text, images turned into `fig:<id>`), `passages` ([sources](../ui/sources.md)), `related` and `beside` ([figures](../ui/figures.md)). `page` returns `None` for an address that does not exist.

Address syntax is `ADDR` in `knowledge.py`: course slug (`cga com la met nav po ppz pu pz savannah ulm chest`), chapter (`10`, or `p1-02` for courses in parts), page (`02`). Course codes are listed in several places, see [rendering](../ui/rendering.md#course-codes).

Not implemented: the app has no index of its own and no text search outside `Library.search` (Cursuri tab, plain words in the page text). The model's search is only `tools/kb.py`.
