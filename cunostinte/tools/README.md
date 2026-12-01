# Întreținerea bazei de cunoștințe

Straturi (progressive disclosure): `AGENTS.md` → `INDEX.md` → `kb/<curs>/INDEX.md` → `kb/<curs>/<capitol>/INDEX.md` → un fișier leaf (text integral din curs).

| Script | Rol |
|---|---|
| `kb.py` | Căutare pentru agenți (BM25 + stemming RO/EN + glosar), ieșire limitată. Lângă pasaje tipărește figurile lor ca Markdown (`leaf_figures`, `figures_about`). Index în cache în directorul temp al sistemului, refăcut automat când se schimbă `kb/`. |
| `build_kb.py` | Împarte cursurile originale în leaf-uri. Curs nou: adaugă-l în `COURSES` (și în `course_info.py`, `AGENTS.md`), rulează doar `build_course` pentru el, apoi curatează. Rescrie leaf-urile și poate completa alt-texte în sursă; rulează-l doar dacă se schimbă sursele. |
| `curate.py` | `status` (ce mai e de curatat), `digest <adresă>` (textul compact al unui capitol), `write < note.txt` (scrie indexul curatat), `check <adresă>` (cifre care nu apar în pagina citată, pagini cu prea puține fapte), `auto` (index extractiv pentru capitolele necuratate, marcat `<!-- auto -->`). |
| `build_indexes.py` | Reface indexurile de curs, rădăcina, glosarul, `CAUTARE.md` și validează tot (`--check` = doar validare). Un index de capitol peste 17 KB își mută faptele în `fapte/NN.md`. |
| `check_kb.py` | Verifică fiecare curs: textul sursă e complet în leaf-uri, fiecare nivel trimite la următorul, mărimi, fapte, căutare. Fără model. |
| `../kb/SINONIME.md` | Limbaj obișnuit → termeni de curs (folosit la căutare). |
| `../kb/INTREBARI.md` | Întrebări de începător → adresa paginii (folosit la căutare). Adaugă aici întrebările ratate. |
| `eval_beginner.txt` | Întrebări de începător pentru `eval.py`. |
| `eval.py` | Măsoară căutarea pe întrebări în română (hit@1/3/6). Rulează după orice schimbare. |
| `course_info.py` | Descrierile cursurilor și tabelul de subiecte din `INDEX.md`. |

Pentru a curata un capitol: `curate.py digest` → scrii note **în română** (format în `curate.py`, reguli în `CURATION_GUIDE.md`) → `curate.py write` → `build_indexes.py` → `eval.py`. Note în bash: folosește un fișier, nu heredoc.

## Principii (surse: Anthropic – contextual retrieval, context engineering, writing tools for agents, skill best practices; llmstxt.org)

- Intrare scurtă, apoi trimiteri: fiecare nivel spune ce conține nivelul următor; nimic nu se citește integral „din precauție”.
- Faptele sunt de sine stătătoare (subiectul e numit în propoziție), cam unul la 600–900 de caractere, cu adresa paginii: o potrivire BM25 este deja un răspuns.
- Ieșirea uneltelor e limitată și spune pasul următor (reformulare, `facts`, `show -s`).
- Nimic din afara cursului nu intră în `kb/`, cu excepția cursului `ulm` (sursă: `Completari-examen-ULM/`, refăcut cu `build_ulm.py`, fiecare afirmație etichetată); contradicțiile sursei sunt marcate `[source unclear]`.
- Faptele din cursurile AR se scriu din textul cursului; ce cere examenul și lipsește din cursuri se scrie în `ulm`. La testarea agenților scoate `chest`. Scorul pe chestionar nu mai măsoară generalizarea, fiindcă `ulm` este scris după el. Codul sare peste un curs al cărui folder lipsește.
