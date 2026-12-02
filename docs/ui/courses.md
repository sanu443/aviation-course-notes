# Cursuri (`app/web/cursuri.js`, `app/library.py`)

Reads the courses without a model. Same page text as the source panel (`Knowledge.page`), drawn by `randeaza`. `chest` (the Chestionar tab) and `ulm` (exam notes, not a course) are left out (`HIDDEN` in `library.py`); `ulm` pages still open in the source panel, without „Citește în curs".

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

„Întreabă" quotes the passage and its address in the message box and the user writes the question; „Explică" sends „Explică-mi pe înțeles acest fragment din curs: …" at once (`intreabaDespre`). `#c-intreaba` „Întreabă asistentul" in the header starts a question about the open page. Every question asked from the reader opens a new conversation, never a follow-up of the one open before (`intreabaAsistentul` with `de = 'curs'`). The same actions are in the right-click menu ([screens](screens.md)); „‹ Înapoi la curs" in the conversation returns to the place.

## Search

`Library.search`: every word present, no diacritics needed, exact phrase and title first; texts are read at the first search. The words found are marked with the CSS highlight `gasit` (`arataGasit`).

Keys: ← → pages, Ctrl+F search, Esc closes the toolbar.

Saved data: [data-and-window.md](../backend/data-and-window.md). `Library.state` drops anything invalid, so a damaged file never breaks the tab. Tests: `test_library.py`, `test_ui.py`.

## What `Library` saves (`app/library.py`)

One file, `cursuri.json` in the data folder; `Library(knowledge, path, load, save)` is given the read and write functions by `main.py`. `Library.state()` rebuilds it on every read and drops anything unknown, so a damaged file never breaks the tab.

| Key | Content |
|---|---|
| `ultim` | course last read (must be a listed course) |
| `marime` | text size in px, 13 to 24, default 17 (`SIZES`) |
| `cursuri.<id>` | `pagina`, `pozitie` (block number + fraction), `citite` (addresses read) |
| `semne` | bookmarked addresses |
| `insemnari` | highlights: `id` (32 hex), `adresa`, `inceput`/`sfarsit` (positions in the shown text, below 10^7), `text` (20 000 characters at most), `culoare` (`galben`, `verde`, `albastru`, `roz`), `nota` (4000 at most), `data` |

Functions: `update` (any of `pagina`+`pozitie`, `citita {adresa, da}`, `semn {adresa, da}`, `marime`), `put_mark` (adds a highlight, or replaces the one with the same id), `drop_mark`, `search`. Contents (`_contents`) come from `kb.manifest`; the introduction chapter of a course is shown as „Introducere și cuprins"; `parte` is set only when a course has two or more parts. All changes run under one lock. The HTTP routes are in [http-api.md](../backend/http-api.md).

`search(query, course=None, limit=60)`: a page matches when it contains every word (diacritics and case ignored, `flat`); score = exact phrase + number of occurrences (capped) + words in the title − introduction page. The result is the page, its title and a fragment of about 220 characters around the first hit. The page texts are read once, at the first search, and kept in memory.

Not implemented: no sync between computers, no export of highlights, no search inside `chest` or `ulm`.
