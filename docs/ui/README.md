# Interface (`app/web/`)

Plain HTML, CSS and JavaScript, no build step, no network: libraries are in `vendor/`. All text Romanian. `index.html` holds every screen as a hidden section; `app.js` shows one (`arata`); `cursuri.js` is the course reader.

| Page | Read it for |
|---|---|
| [screens.md](screens.md) | Screens, element ids, sign-in and chat flow, menu |
| [question-box.md](question-box.md) | Model button in the question box, ChatGPT plan usage and alerts |
| [rendering.md](rendering.md) | Markdown, formulas, figures, source buttons, security |
| [figures.md](figures.md) | How figures get into an answer |
| [sources.md](sources.md) | „Surse din curs", the side panel, highlighted paragraphs |
| [courses.md](courses.md) | Cursuri: reader, place, highlights, notes, search |
| [quiz.md](quiz.md) | Chestionar: sources, data, behaviour |

## Look and wording

The person using the app is senior and authoritative; the interface must look sober and professional.

- Text: Romanian, formal („dvs."); states impersonal („Se analizează întrebarea…", „Se redactează răspunsul…", „Răspunsul a fost oprit."); buttons a short imperative („Copiază", „Cere explicația asistentului", „Resetează răspunsurile"). The diagnostic report is called „Log" in the UI („Salvează Log-ul", tooltip „Pentru debug").
- Design: one accent-filled button for the main action of a screen („Conversație nouă", „Conectare cu ChatGPT"); outlined secondary buttons (`.secundar`, `#c-intreaba`, `.q-intreaba`); small radii (8–14 px); small grey capitals for group labels (`.eticheta`, `.mm-titlu`, `.surse-titlu`).
- Themes: light (default) and dark only ([screens](screens.md#theme)).

No suggested questions may be added to the UI. The app may compose a question only from what the user pointed at (a selection, a page, a quiz question), and it is shown as the user's own message.
