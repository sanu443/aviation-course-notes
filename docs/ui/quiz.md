# Chestionar

Works offline, no model (except the explicit „Întreabă asistentul"). Data from `/api/chestionar` (`Knowledge._questions`), drawn by `deseneazaChestionar` and `intrebare`.

| Set | Source | Label |
|---|---|---|
| Oficiale din 2021 | `cunostinte/kb/chest/` | Official, Aeroclubul României |
| Teste de la Aerodrom Barza | `cunostinte/Chestionare-neoficiale-aerodrombarza/intrebari-noi.md` | Unofficial, key not verified |

The label is always visible (`#q-nota`). Barza categories appear only if their subject has a course (`COURSE_OF`).

`parse_questions`: options are mixed with a fixed seed (the official key is always „a"), „all of the above" stays last, duplicates and a stray "Java" option are dropped; a flagged key shows „Atenție". Choices live only in the page (`alegeri`) and are lost on restart.

„Cere explicația asistentului" under each question (and on right-click) sends the question, its options and the indicated answer in a new conversation; the text says which set it is from, official or unofficial (`textIntrebare`). The answer only names the set: `cunostinte/AGENTS.md` („Întrebări de examen") forbids citing the question file, its address or its original option order, and the page shows no source button for `chest/…`.

## Controls and state

Two tabs (`#q-surse`, one per set, with the question count); search `#q-cauta` (every word, no diacritics, over question and options); `#q-arata` shows all answers; `#q-reia` clears the choices. Categories open on demand (`deschise`; all matching open while searching) and their questions are drawn when first opened. `/api/chestionar` is fetched once per page load. A choice marks the option right (`bun`) or wrong (`rau`) and shows the right one.

Server side: `category` splits „3. Name" into number, name and course (`COURSE_OF`); `plain` strips Markdown and `$…$`; `parse_questions(text, level)` reads `##` blocks (official) or `###` blocks (unofficial). A question number starting with `N` is unofficial and the page shows it without the `N`. Not implemented: no timed exam, no score, no random draw, no record of wrong answers.
