# Chestionar

Works offline, no model. Data from `/api/chestionar` (`Knowledge._questions`), drawn by `deseneazaChestionar` and `intrebare`.

| Set | Source | Label |
|---|---|---|
| Oficiale din 2021 | `cunostinte/kb/chest/` | Official, Aeroclubul României |
| Teste de la Aerodrom Barza | `cunostinte/Chestionare-neoficiale-aerodrombarza/intrebari-noi.md` | Unofficial, key not verified |

The label is always visible (`#q-nota`). Barza categories appear only if their subject has a course (`COURSE_OF`).

`parse_questions`: options are mixed with a fixed seed (the official key is always „a"), „all of the above" stays last, duplicates and a stray "Java" option are dropped; a flagged key shows „Atenție". Choices live only in the page (`alegeri`) and are lost on restart.
