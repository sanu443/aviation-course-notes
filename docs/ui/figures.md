# Figures in answers

1. **The model shows them** (works in any agent run in `cunostinte/`). `cunostinte/tools/kb.py` prints ready Markdown lines, an image whose path is the original file in `AR-…`:
   - `ask`: the figures beside the passages it returned (at most 4), under „Figuri lângă aceste pasaje";
   - `show`: each figure in its place in the page;
   - `figs`: by subject.

   The section „Figuri" of `cunostinte/AGENTS.md` tells the model to copy the line under the paragraph it illustrates. `poze` turns the path into `/fig/<id>`.
2. **Safety net in the page.** `figuri` (`app.js`) asks `/api/figuri` after the answer. If the answer has no picture, the ones marked `paragraf` (at most 3) appear under the text (`.figuri-raspuns`). All others stay in the closed list „Figuri din paginile citate". The saved text is not changed.

## Which figure belongs to which paragraph

| Where | Rule |
|---|---|
| `leaf_figures` (`tools/kb.py`) | Caption = the „Fig …" line just after the picture. Its paragraphs = the text before it (about 200 characters), the one after it, and any that names its number |
| `figures_about` (`tools/kb.py`) | For `ask`: at least 45 % of the paragraph's words, rare ones counting more, are in the returned text |
| `beside` (`app/knowledge.py`) | For an answer: same paragraphs, compared with each block of the answer (the shorter of the two counts), or the caption's words are in the answer |
| `related` (`app/knowledge.py`) | `beside` first, then the other figures of the cited pages by shared words |

Change which figures the model gets in `tools/kb.py`, then run `python tools/eval.py` and `python tools/check_kb.py` in `cunostinte/`. Tests: `test_library.py`.
