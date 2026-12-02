# Screens (`index.html`, `app.js`)

| Screen | Section | Shown by |
|---|---|---|
| Starting, fatal error | `#splash` | `porneste` |
| Sign-in | `#conectare` | `arataConectare` |
| Application | `#app` | `intra` |

## Sign-in

`#pas-start`: `#b-chatgpt`, `#b-conectare` (GitHub), `#c-ghe` + `#i-gazda` (company address), `#b-inapoi`, `#b-cod` (GitHub code). `#pas-asteptare`: text, code, reopen page, consent, cancel. `#b-jurnal-conectare` saves the journal when sign-in does not work.

`conecteaza(furnizor, metoda)` posts `conectare` and polls `conectare_stare` every 700 ms until `gata`, `nimic` or `eroare`. After the first ChatGPT sign-in `primaData` shows a one-time notice.

## Application

Layout, left to right: sidebar `#bara`, the main area `main` (one of chat, Cursuri, Chestionar; `vedere`), and the side panel `#panou` (a course page beside the conversation).

### Sidebar `#bara`

Top to bottom: brand header `.bara-sus` (icon and the one line „Aeroclubul României", no subtitle; `#b-ascunde` hides the sidebar), `#b-nou` „Conversație nouă" (accent-filled; `nou`), the sections `.sectiuni` (`#b-cursuri`, `#b-chestionar`; the open one has class `activ`: tinted background and an accent bar on the left), the label „Istoric conversații" (`.eticheta`), search `#i-cauta`, the list `#lista` (`deseneazaLista`: Azi, Ieri, Ultimele 7 zile, Mai vechi; rename and delete on hover) and the account button `#b-cont`. 

Search: `lista` posts `conversatii` with the typed words (after a 200 ms pause; an older answer arriving late is dropped). The server looks in titles and in all messages; all words must occur, case and diacritics ignored. A hit that is not in the title shows the words in context under the title (`.fragment`, class `cu-fragment` on the row); with no hit `p.gol` says „Nicio conversație nu conține aceste cuvinte.". Not done: no ranking, no highlighting inside the opened conversation.

Width: the handle `#bara-maner` (right edge) is dragged with `redimensionabil` (the same function serves `#panou-maner`): 220 to 480 px, kept in `localStorage` `bara-latime` (panel: `panou-latime`), double click resets.

Under 860 px the sidebar collapses (`bara`) and `#b-arata` shows it again.

### Account menu `#meniu`

Opened by `#b-cont`: `#s-furnizor` „Abonament" (GitHub Copilot or ChatGPT; `schimba`), `#s-tema` „Temă" ([theme](#theme)), then `#b-jurnal` „Salvează Log-ul" (tooltip „Pentru debug"; `salveazaJurnal`), `#b-jurnal-folder` „Folderul cu log-uri" (opens the folder of the [journal](../backend/journal.md) in Explorer) and `#b-deconectare`. Switching to a subscription that is not signed in opens sign-in with „Înapoi la …" (`#b-inapoi`). Switching is refused while an answer is written.

### Chat `#chat`

- `#flux` scrolls `#mesaje`. `#gol` is the empty state: icon, title, one line on what the assistant does, how to ask from Cursuri and Chestionar. No suggested questions.
- `#compune`, the question box: `#i-text` (Enter sends, Shift+Enter new line), the model button `#b-model` ([question box](question-box.md)), then `#b-trimite` or, while this conversation is answered, `#b-opreste`.
- `#b-inapoi-curs` appears when the question was started from the course reader and returns to the page being read.
- `#plan-chatgpt` under the box shows while ChatGPT is active ([usage](question-box.md#chatgpt-plan-usage)).

### Side panel and dialogs

Side panel `#panou`: a course page (`deschidePagina`, see [sources](sources.md)), with „Deschide în Cursuri" (`#b-citeste`). Dialogs: `#lupa` (picture), `#intreaba` (confirm, rename, notices; `intreaba`), `#jurnal-gata` („Log-ul a fost salvat"; `salveazaJurnal`), `#cadere` („Aplicația nu s-a închis normal data trecută"; `anuntaCadere` shows it when `stare` has `cadere`; „Salvează Log-ul" or „Nu acum", then `cadere_vazuta`; see [crashes](../backend/crashes.md)).

## Answering

`trimite` reads the stream and redraws at most once per frame. One answer at a time (`ruleaza`); the user may open other conversations meanwhile. After a reload `urmareste` polls until the answer is saved. A last message without answer gets „Încearcă din nou" (`reia`); a failed one also „Salvează Log-ul" (tooltip „Pentru debug").

## Asking about what is on screen

`intreabaAsistentul(text, acum, de)` puts `text` in a conversation. With `de` = `curs` or `chestionar` (everything asked from Cursuri or Chestionar) it first starts a new conversation (`nou`), so such a question never continues an earlier one; without it (selection in an answer or in the side panel) the open conversation goes on. The text is sent at once (`acum`, if nothing is being answered and the box is empty) or left in the box to be completed. Used by the course reader (`#c-intreaba`, the selection toolbar), the quiz (`.q-intreaba`; `textIntrebare` names the set as official or unofficial) and the right-click menu.

Right-click menu `#ctx`: `meniuCtx` returns the entries for the thing under the mouse (course selection, selection in an answer or in the side panel, course page, quiz question, answer, conversation in the list). Text boxes keep Windows' own menu; elsewhere the browser's menu is hidden.

Script errors of the page go to the journal through `/api/jurnal`.

## Theme

Two themes, chosen in the account menu: „Luminoasă (implicit)" (`light`, the default) and „Întunecată" (`dark`). `tema` sets the attribute `data-tema` on `<html>`; any other saved value (older versions offered more) is shown as `light`. `index.html` starts with `data-tema="light"`, so the start screen is light before the settings are read. The default is in `main.py:settings`. Colours are CSS variables at the top of `style.css` (`:root` = light, `:root[data-tema=dark]`); new styles use only these variables, so both themes follow.
