# Cursuri (`app/web/cursuri.js`, `app/library.py`)

Reads the courses without a model. Same page text as the source panel (`Knowledge.page`), drawn by `randeaza`. `chest` is left out (it is the Chestionar tab).

| Part | Elements | Functions |
|---|---|---|
| Shelf: courses, progress, search in all | `#c-raft`, `#c-grila`, `#c-cauta-tot` | `raft` |
| Reader: course choice, text size, bookmark, panel | `#c-cititor`, `#c-foaie`, `#c-text` | `citeste`, `marime` |
| Left panel: Cuprins, Caută, Însemnări | `#c-lateral`, `#c-file` | `fila`, `deseneazaCuprins`, `cautare`, `deseneazaInsemnari` |
| Toolbar over a selection or highlight | `#c-pop`, `#c-nota` | `pop`, `noteaza`, `intreabaDespre` |

## Place

The tab opens the last course at the last page and position; each course keeps its own (`stareCurs`). Position = block number + part of the block scrolled (`pozitie`, `lasaPozitia`), so window and text size do not matter. Saved half a second after scrolling, and when leaving (`retinePozitia`, `pagehide`). Pictures are loaded first (`poze_gata`); until then (`asezata` false) scrolling counts as nothing.

A page is read when its end is reached, when „Pagina următoare" is pressed, or by `#c-citita`.

## Highlights

A highlight = page, start and end in the shown text, the words, colour, note. `unitati` lists the shown text (a formula counts as one character); `dinSelectie` turns a selection into positions; `puneInsemnari` wraps them in `<mark>`. If the course text changed, the same words are looked for; if absent, the highlight stays only in the list.

„Întreabă" quotes the passage and its address in the message box; the user writes the question and sends it. Nothing is suggested or sent by the app.

## Search

`Library.search`: every word present, no diacritics needed, exact phrase and title first; texts are read at the first search. The words found are marked with the CSS highlight `gasit` (`arataGasit`).

Keys: ← → pages, Ctrl+F search, Esc closes the toolbar.

Saved data: [data-and-window.md](../backend/data-and-window.md). `Library.state` drops anything invalid, so a damaged file never breaks the tab. Tests: `test_library.py`, `test_ui.py`.
