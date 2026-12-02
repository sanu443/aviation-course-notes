# Figures in answers

1. **The model shows them** (works in any agent run in `cunostinte/`). `cunostinte/tools/kb.py` prints ready Markdown lines, an image whose path is the original file in `AR-…`:
   - `ask`: the figures beside the passages it returned (at most 4), under „Figuri lângă aceste pasaje";
   - `show`: each figure in its place in the page;
   - `figs`: by subject.

   The section „Figuri" of `cunostinte/AGENTS.md` tells the model to place a figure the way a textbook does: only when it shows exactly what the paragraph explains, announced by that paragraph („Figura de mai jos arată …"), right after it, with the following text continuing from what it shows. A figure that only shares the subject is left out. `poze` turns the path into `/fig/<id>`.
2. **No figures added by the page.** An answer shows only the figures the model placed in its text. The page used to add the figures beside the cited paragraphs under an answer without any; that was removed because such a figure appears without text that introduces it. `/api/figuri` still exists but the page does not call it.

## Which figure belongs to which paragraph

| Where | Rule |
|---|---|
| `leaf_figures` (`tools/kb.py`) | Caption = the „Fig …" line just after the picture. Its paragraphs = the text before it (about 200 characters), the one after it, and any that names its number |
| `figures_about` (`tools/kb.py`) | For `ask`: at least 45 % of the paragraph's words, rare ones counting more, are in the returned text |
| `beside` (`app/knowledge.py`) | For an answer: same paragraphs, compared with each block of the answer (the shorter of the two counts), or the caption's words are in the answer |
| `related` (`app/knowledge.py`) | `beside` first, then the other figures of the cited pages by shared words |

Change which figures the model gets in `tools/kb.py`, then run `python tools/eval.py` and `python tools/check_kb.py` in `cunostinte/`. Tests: `test_library.py`.

## Details

- `related(addrs, text, limit=6)` returns `{id, legenda, adresa, paragraf}`; `paragraf` is true for the figures `beside` found. Figures whose file is missing are dropped. `/api/figuri` returns this list (not used by the page).
- `beside` keeps a figure at a score of 0.45 or more, three at most. Scores use `kb.word_weight` (rare words weigh more); the table is built once, at the first call.
- `related` scores the remaining figures of the cited pages by the words they share with the answer (caption 3, heading 2, alt text 1.5, text around it 1, times the word's rarity). Nothing in the interface shows them.
- The emblem in every course header (`LOGO`) is never a figure.
- Not implemented: no gallery of figures, no search by figure in the interface; `python tools/kb.py figs` is the model's tool only.
