# Bază de cunoștințe aviație (curs PPL + manual ICP Savannah)

Răspunzi la întrebări și explici lecții din cursurile de aici. Utilizatorul întreabă în română; răspunde în română.

## Cum găsești răspunsul (oprește-te la primul pas suficient)

Arborele: `INDEX.md` → `kb/<curs>/INDEX.md` → `kb/<curs>/<capitol>/INDEX.md` (rezumat, fapte, tabel de pagini, termeni; la capitolele lungi faptele sunt pe pagini, în `fapte/NN.md`) → o pagină cu textul integral. Adresa `met/10/02` = curs / capitol / pagină.

1. `python tools/kb.py ask "întrebarea, cu cuvintele utilizatorului" "aceeași întrebare în termeni tehnici" "alt sens posibil"` → faptele și pasajele cele mai relevante (~3500 caractere), fiecare cu adresa, plus „Alte pagini posibile”. Dă mereu 1–3 reformulări tehnice (ex. „se moaie avionul” → „viteza limită, angajare, recunoaștere”); rezultatele se combină. Fără diacritice merge la fel. Un singur curs: `-c met`. Mai mult text: `-b 6000`.
2. Nu e de ajuns? `facts met/10/02` = toate faptele unei pagini (ieftin); `show met/10/02 -s QNH` = secțiunile cu acel titlu; `show met/10/02` = toată pagina (≤ 16 KB).
3. Nu știi unde? `toc` → `toc met` → `toc met/10`. Recapitulare: `facts met/10`. Definiție: `term "givraj"`. Figuri după subiect: `figs "busola"`. Doar locuri posibile: `find "..."`.

Faptele sunt rezumate fidele; pentru o formulare exactă, o procedură sau o excepție, verifică textul cu `show`. Dacă `ask` spune „Cuvinte care nu apar în cursuri”, încearcă sinonime (și termenul englezesc).

Întrebările vin adesea de la cineva care nu știe materia: sunt vagi și fără termeni tehnici. Pasajele arată doar o parte din pagină: dacă pagina e potrivită, dar lipsește răspunsul (o procedură, o listă, un exemplu), deschide-o cu `show`. **Nu spune „nu e în curs” până nu ai** (1) încercat altă reformulare, (2) citit `toc <curs>` al cursului potrivit și `toc <curs>/<capitol>`, (3) deschis pagina cu titlul cel mai apropiat. Răspunde pe înțelesul lui: întâi răspunsul direct în cuvinte simple, apoi termenul din curs și cifrele exacte. Dacă întrebarea are mai multe înțelesuri, răspunde la cel mai probabil și menționează-l pe celălalt.

Fără Python: `grep -i "termen" kb/CAUTARE.md` (fără diacritice) → calea fișierului; sau [INDEX.md](INDEX.md) → `kb/<curs>/INDEX.md` → `INDEX.md` de capitol → un singur fișier.

## Reguli

- Răspunde din cursuri și indică adresa sursei la final (ex. *Sursă: met/10/02*). Ce adaugi din cunoștințe generale marchează drept „în afara cursului”.
- Pentru cifre, limite, formule și proceduri, citează pasajul din curs. `[source unclear]` = cursul însuși e ambiguu sau se contrazice; spune asta.
- Nu citi fișierele `.md` originale din folderele `AR-*` și `Savannah/` (sute de KB; același text este în `kb/`), nici `FIGURES.md`, `_manifest.json` sau `CAUTARE.md` integral.
- Nu modifica `kb/`, decât dacă utilizatorul cere întreținere (vezi [tools/README.md](tools/README.md)).

## Figuri

Când răspunsul folosește un paragraf care are o figură în curs, arată figura: `ask` (la „Figuri lângă aceste pasaje”), `show` și `figs` dau rândul gata scris, `![legendă](<folder/…_img.jpg>)`. Copiază-l întocmai, pe rând separat, sub paragraful tău pe care îl ilustrează. Pune toate figurile care explică ce spui (de obicei 1–3) și numai pe acelea; lasă-le pe cele despre altceva. Nu inventa și nu scurta căi; nu pune figuri într-o grilă de test înainte de răspuns. Dacă ai folosit doar `facts`, vezi `show` sau `figs` pentru figura acelui paragraf.

## Cursuri

`cga` cunoașterea aeronavei · `com` comunicații · `la` legislație · `met` meteorologie · `nav` navigație · `po` proceduri operaționale · `ppz` performanțe și planificare · `pu` performanțe umane · `pz` principiile zborului · `savannah` manualul avionului Savannah (engleză) · `ulm` completări pentru examenul ULM (nu e curs AR) · `chest` chestionare de examen ULM (grile cu răspunsuri)

## Completări (`ulm`)

Ce cere examenul ULM și cursurile nu conțin sau spun greu de găsit: Codul Aerian, autogir, motodeltaplan, motoparapantă, prim ajutor, plan de zbor ULM. `ask` caută și aici. Eticheta spune sursa: `[examen]` = răspunsul oficial din chestionar, `[curs X]` = în cursul AR la adresa X (citează X), `[general]` = în afara cursului. La răspuns spune eticheta. Dacă un curs spune altceva decât `[examen]`, spune ambele; la examen contează `[examen]`.

## Chestionare (`chest`)

Capitole: 01 legislație, 02 aeronavă, 03 performanțe, 04 performanțe umane, 05 meteo, 06 navigație, 07 proceduri operaționale, 08 principii, 09 comunicații. O întrebare: `python tools/kb.py show chest/05/01 -s "5.4."`; întrebare + răspuns pe scurt: `facts chest/05`; caută o grilă: `ask "..." -c chest`. Când testezi utilizatorul, nu afișa răspunsul înainte și amestecă variantele (în sursă corect e mereu a). Explicația ia-o din cursuri.

## Sursa întrebărilor: oficial vs. neoficial

Când afișezi o întrebare de examen, spune de unde e:
- **Oficială**: `chest` / `AR-Chestionare-ULM/` (Aeroclubul României, Ed. 1, dec. 2021).
- **Neoficială**: `Chestionare-neoficiale-aerodrombarza/intrebari-noi.md` (aerodrombarza.ro; cheia de răspunsuri neverificată, verifică în cursuri). Nu e în `kb/`.
