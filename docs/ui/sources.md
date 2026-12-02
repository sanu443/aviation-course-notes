# Sources of an answer

The model cites course pages by address (`met/02/01`) after each paragraph and in a closing list; `cunostinte/AGENTS.md` („Reguli") asks for that, for the course's own wording on definitions and numbers, and for no answer the courses do not hold. The page turns those addresses into something a reader can follow.

| Part | What the reader sees | Functions |
|---|---|---|
| Card under the answer | „Surse din curs": course, chapter › page, § section, „Arată paragraful" | `surse` (`app.js`), `/api/surse` |
| Codes in the text | buttons named „Curs › pagina" once the card is known | `randeaza`, `surse` |
| Side panel | page in blocks; the answer's blocks highlighted, ‹ › between them, header „Curs › capitol" | `deschidePagina`, `mergiLa` |
| Panel width | half the window by default (at least 560 px; never under 420 px, and never so wide that less than 640 px is left for the rest), dragged at the left edge, kept (`localStorage` `panou-latime`); double click resets | `#panou-maner` |

A new answer opens its first source by itself if the window is at least 1100 px wide and the conversation is on screen. Answers loaded from history only get the card. `chest/…` is never a source ([quiz](quiz.md)).

## Which paragraphs are highlighted

`Knowledge.passages` (`app/knowledge.py`) splits the page text at blank lines (`BLOCKS`; `deschidePagina` splits the same way, so indexes match). Headings, pictures, captions and blocks under 5 words are skipped. A block's score is the weighted share of its words found in the answer, or in one paragraph of the answer (the smaller of the two counts, at least 3 words in common). Blocks at 0.5 or more are highlighted (at most 5); if none, the best one at 0.35 or more. `sectiune` = the heading above the first. Quoting the course, as the rules ask, makes the match exact; a loose paraphrase of a short definition may light the neighbouring one.

Tests: `test_server.py` (`surse`, `pagina` with `text`), `test_ui.py` (card, auto-open, highlight, width).
