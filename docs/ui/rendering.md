# Rendering an answer (`randeaza` in `app.js`)

1. Formulas (`$…$`, `$$…$$`, `\(…\)`, `\[…\]`) are set aside, then drawn with KaTeX.
2. `poze`: figure files named by the model (`AR-…/<32 hex>_img.jpg`) become `/fig/<first 8 hex>`.
3. marked → DOMPurify (no forms, frames, styles, ids, classes).
4. Pictures that are not `/fig/…` are removed; the others become zoomable figures. Non-http links become text.
5. Addresses such as `met/10/02` become source buttons that open the page in the side panel.

Which figures an answer shows: [figures.md](figures.md).

## Course codes

The list of codes appears in four places; a new course must be added to all: `ADDR` in `app/knowledge.py`, and `CURSURI`, the regex in `randeaza`, the regex in `figuri` (without `chest`) in `app.js`.

## Server side (`Knowledge` in `app/knowledge.py`)

- `_scan_figures` reads the images of every `kb/` page at start: id = first 8 hex of the file name.
- `related`, `beside`: see [figures.md](figures.md).
- `page` returns a page without conversion noise (generated image descriptions, navigation lines).
