# Screens (`index.html`, `app.js`)

| Screen | Section | Shown by |
|---|---|---|
| Starting, fatal error | `#splash` | `porneste` |
| Sign-in | `#conectare` | `arataConectare` |
| Application | `#app` | `intra` |

## Sign-in

`#pas-start`: `#b-chatgpt`, `#b-conectare` (GitHub), `#c-ghe` + `#i-gazda` (company address), `#b-inapoi`, `#b-cod` (GitHub code). `#pas-asteptare`: text, code, reopen page, consent, cancel.

`conecteaza(furnizor, metoda)` posts `conectare` and polls `conectare_stare` every 700 ms until `gata`, `nimic` or `eroare`. After the first ChatGPT sign-in `primaData` shows a one-time notice.

## Application

- Sidebar `#bara`: new conversation, Cursuri, Chestionar, search, list (`deseneazaLista`: Azi, Ieri, Ultimele 7 zile, Mai vechi), account button. Collapses under 860 px (`bara`).
- Account menu `#meniu`: `#s-furnizor` (subscription, `schimba`), `#s-model`, `#s-tema`, `#b-deconectare`. The model is remembered per subscription (`cheieModel`). Switching to one that is not signed in opens sign-in with „Înapoi la …" (`#b-inapoi`). Switching is refused while an answer is written.
- `vedere` shows one of `#cursuri` ([courses](courses.md)), `#chestionar` ([quiz](quiz.md)), `#chat`.
- Chat: `#flux` (scroll), `#mesaje`, `#compune` (Enter sends, Shift+Enter new line). `#plan-chatgpt` shows while ChatGPT is active.
- Side panel `#panou`: a course page (`deschidePagina`), with „Deschide în Cursuri" (`#b-citeste`). Dialogs: `#lupa` (picture), `#intreaba` (confirm, rename, notices; `intreaba`).

## Answering

`trimite` reads the stream and redraws at most once per frame. One answer at a time (`ruleaza`); the user may open other conversations meanwhile. After a reload `urmareste` polls until the answer is saved. A last message without answer gets „Încearcă din nou" (`reia`).

Theme: `tema`, attribute `data-tema` on `<html>`; colours are CSS variables in `style.css`.
