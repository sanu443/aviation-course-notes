# Rendering an answer (`randeaza` in `app.js`)

1. Formulas (`$…$`, `$$…$$`, `\(…\)`, `\[…\]`) are set aside, then drawn with KaTeX.
2. `poze`: figure files named by the model (`AR-…/<32 hex>_img.jpg`) become `/fig/<first 8 hex>`.
3. marked → DOMPurify (no forms, frames, styles, ids, classes).
4. Pictures that are not `/fig/…` are removed; the others become zoomable figures. Non-http links become text.
5. Addresses such as `met/10/02` become source buttons that open the page in the side panel. In an answer (`randeaza(…, true)`) each page is named once: `oSinguraData` drops later repeats (the model cites after every paragraph and again in a final „Surse:" line), then an empty „()" and a „Surse:" line left with no page; the card „Surse din curs" lists every page anyway. The list of codes is also in `ADRESA`.

Which figures an answer shows: [figures.md](figures.md).

## Course codes

The list of codes appears in several places; a new course must be added to all: `ADDR` in `app/knowledge.py`, and in `app.js` `CURSURI`, `ADRESA`, `ADRESE_CURS` and the regex in `randeaza` (both without `chest`: exam questions are seen only in the Chestionar tab, so `chest/…` in an answer is plain text, not a source button).

## Server side (`Knowledge` in `app/knowledge.py`)

- `_scan_figures` reads the images of every `kb/` page at start: id = first 8 hex of the file name.
- `related`, `beside`: see [figures.md](figures.md).
- `page` returns a page without conversion noise (generated image descriptions, navigation lines).

## Details

- `randeaza(md, tinta, raspuns)`: an image whose Markdown is not yet closed is cut while the answer streams. A link `fig:<id>` becomes `/fig/<id>`; a picture that fails to load removes its figure; a click opens `#lupa` (zoom dialog). `http(s)` links open outside, other links become plain text. Formulas are drawn with `throwOnError: false`, `trust: false`.
- `poze` matches three shapes of file reference: a Markdown image or link, a path in backticks, a bare `AR-…`/`Savannah/…` path.
- Button text: `CURSURI[code] · chapter/page` (parts shown as „partea 1, …"); `surse` later renames them „Curs › page title".
- Not implemented: no syntax highlighting of code, no copy of formulas as TeX, no edit of an answer.
