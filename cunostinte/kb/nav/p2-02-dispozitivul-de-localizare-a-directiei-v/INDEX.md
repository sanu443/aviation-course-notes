🧭 Path: [KB](../../../INDEX.md) › [Navigație](../INDEX.md) › 2. Dispozitivul de localizare a direcției VHF (VDF)

# 2. Dispozitivul de localizare a direcției VHF (VDF)

> Sursă: `AR-NCN-ATO/AR-NCN-ATO.md` liniile 6007–6549

**Summary:** Dispozitivul de localizare a direcției VHF (VDF): cum funcționează, relevmente QDM/QDR/QTE, clasele de precizie A-D, zborul spre și dinspre stația VDF după QDM, survolarea stației, alte utilizări. Răspunde la „ce este QDM” și „cum zbor spre o stație după QDM”.

## Key facts

- VDF: antene de la unele aerodromuri detectează direcția semnalelor VHF-COM de la un avion și o afișează controlorului (de obicei de apropiere) ca linie radială pe tub catodic sau ca relevment digital; nu necesită echipament în avion în afară de VHF-COM. → [01](01-2-dispozitivul-de-localizare-a-directiei-vhf-vdf.md)
- Prin QDM pilotul se poate îndrepta spre stația terestră; stațiile cu VDF se numesc homer (ex. Tuzla homer); la sol sunt necesare antene de tip H sau Doppler. → [01](01-2-dispozitivul-de-localizare-a-directiei-vhf-vdf.md)
- Vechiul manual homer folosea o antenă ADF rotită manual și cerea transmisii lungi de la avion; echipamentul modern este automat și afișează direcția după o transmisie scurtă VHF-COM. → [01](01-2-dispozitivul-de-localizare-a-directiei-vhf-vdf.md)
- Relevmente cerute de la operatorul VDF: QDM = relevment magnetic către stație; QDR = relevment magnetic de la stație (reciproca lui QDM, similar unui radial VOR); QTE = relevment adevărat de la stație, util pentru a trasa pe hartă o linie de poziție în raport cu nordul adevărat. QDM este cel mai folosit. → [02](02-2-2-informatii-disponibile-de-la-adf.md)
- QDM este capul pe care trebuie să-l ia avionul pentru a merge direct la stație în condiții de vânt zero; cu vânt lateral trebuie aplicat un unghi de corecție a vântului (WCA) pentru a evita un drum curbat („curba câinelui”). → [02](02-2-2-informatii-disponibile-de-la-adf.md)
- La vitezele avioanelor ușoare pilotul cere în mod normal QDM aproximativ la fiecare jumătate de minut și modifică HDG dacă e nevoie. → [02](02-2-2-informatii-disponibile-de-la-adf.md)
- Dacă QDM este luat drept cap cu vânt lateral, avionul deviază în direcția vântului și QDM se schimbă (ex. QDM 080 devine 075, pilotul virează ușor stânga de la HDG 080°M la 075°M), rezultând un traseu curbat și sosire aproximativ împotriva vântului; sosirea e mai eficientă folosind WCA. → [02](02-2-2-informatii-disponibile-de-la-adf.md)
- Clasele de precizie a relevmentului VDF: A ±2°, B ±5°, C ±10°, D mai puțin precis decât C; echipamentul modern atinge ±1°. → [02](02-2-2-informatii-disponibile-de-la-adf.md)
- Precizia VDF este afectată de erori de locație (reflexii de la denivelări, clădiri, aeronave, vehicule) și de erori de propagare (propagare neregulată peste terenuri diferite, mai ales la distanță mare). → [02](02-2-2-informatii-disponibile-de-la-adf.md)
- Zborul către stația VDF: pentru un drum dorit se menține QDM egal cu drumul dorit (ex. drum 080°M către stație: QDM 080 constant); operatorul poate comunica QDM dar nu capul pentru corecția vântului lateral, pe care îl determină pilotul; dacă WCA este corect, QDM rămâne același. → [03](03-zborul-catre-o-statie-vdf-folosind-qdm.md)
- QDM dat de ATC funcționează ca un „RMI vorbitor”; dacă QDM se deplasează la dreapta valorii dorite, avionul a deviat la stânga drumului și se virează la dreapta (crește HDG) pentru a-l reintercepta; dacă QDM se deplasează la stânga, avionul a deviat la dreapta și se virează la stânga (scade HDG). → [03](03-zborul-catre-o-statie-vdf-folosind-qdm.md)
- Exemple către stație: cu HDG 070 și QDM 085 (față de dorit 080) se virează dreapta (ex. MH 090) până la QDM 080, apoi cap de menținere ex. MH 065; cu QDM 075 se virează stânga (ex. MH 060) până la QDM 080, apoi MH 065. → [03](03-zborul-catre-o-statie-vdf-folosind-qdm.md)
- În vânt cunoscut se pornește de la WCA estimat; în vânt necunoscut se ia QDM drept cap magnetic și se corectează pe măsură ce QDM se schimbă; găsirea WCA prin încercări dă un drum sinusoidal și mai multe schimbări de cap, iar cu vânt schimbător capul se modifică continuu. → [03](03-zborul-catre-o-statie-vdf-folosind-qdm.md)
- Regulă către stație: virezi la dreapta dacă QDM se deplasează la dreapta valorii dorite și la stânga dacă se deplasează la stânga. → [03](03-zborul-catre-o-statie-vdf-folosind-qdm.md)
- Zborul dinspre stația VDF: QDM este reciproca drumului dinspre stație (ex. drum 060°M dinspre stație: se menține QDM 240). → [04](04-zborul-dinspre-o-statie-vdf.md)
- Dinspre stație, dacă QDM declarat se deplasează la dreapta, avionul a deviat la stânga și se virează la dreapta; dacă se deplasează la stânga, avionul a deviat la dreapta și se virează la stânga (aceleași indicații ca la zborul spre stație); exemple: MH 060 apoi MH 055 pentru QDM 240; MH 050 cu deriva 10° apoi MH 040 și MH 045 cu WCA 15° în vânt [source unclear: exemplele sunt confuze]. → [04](04-zborul-dinspre-o-statie-vdf.md)
- Reguli de zbor pe rută: spre stație QDM = drumul dorit; dinspre stație QDM = reciproca drumului dorit [source unclear: textul scrie „(180 - QDM)”]; se alege inițial un cap cu cel mai bun WCA estimat; spre sau dinspre stație, QDM care se deplasează la stânga înseamnă viraj la stânga, la dreapta înseamnă viraj la dreapta (QDM declarat = instrument de comandă). → [04](04-zborul-dinspre-o-statie-vdf.md)
- La survolarea stației VDF operatorul nu mai poate determina direcția semnalului (comunicațiile voce se aud normal) și raportează „relevment zero”; dacă drumul dinspre stație diferă mult de cel spre stație, pilotul ia un cap de interceptare până se stabilește QDM-ul dinspre stație. → [04](04-zborul-dinspre-o-statie-vdf.md)
- Cererile de QDM trebuie să fie mai dese cu cât avionul e mai aproape de stație, pentru ajustări ale capului. → [04](04-zborul-dinspre-o-statie-vdf.md)
- Alte utilizări ale VDF: un QDM cerut la survolare verifică dacă stația e într-adevăr survolată; o linie de poziție VDF se combină cu una de la VOR, NDB sau altă stație VDF pentru a fixa poziția. → [04](04-zborul-dinspre-o-statie-vdf.md)

## Leaves

| File | Covers | Keywords (RO / EN) | Fig. |
|---|---|---|---|
| [01-2-dispozitivul-de-localizare-a-directiei-vhf-vdf.md](01-2-dispozitivul-de-localizare-a-directiei-vhf-vdf.md) | Principiul VDF, stațiile homer, antenele H și Doppler, VDF manual și automat. | VDF, VHF DF, direction finder, homer, QDM, antenă Doppler, radiogoniometru | 2 |
| [02-2-2-informatii-disponibile-de-la-adf.md](02-2-2-informatii-disponibile-de-la-adf.md) | Relevmente QDM, QDR, QTE, efectul vântului lateral asupra QDM și clasele de precizie A-D. | QDM, QDR, QTE, WCA, relevment magnetic, relevment adevărat, clasă A, precizie, curba câinelui | 3 |
| [03-zborul-catre-o-statie-vdf-folosind-qdm.md](03-zborul-catre-o-statie-vdf-folosind-qdm.md) | Zborul către o stație VDF folosind QDM, corecții stânga/dreapta, vânt cunoscut sau necunoscut. | zbor spre stație, QDM, WCA, interceptare, RMI vorbitor, drum sinusoidal | 7 |
| [04-zborul-dinspre-o-statie-vdf.md](04-zborul-dinspre-o-statie-vdf.md) | Zborul dinspre stație, reguli de zbor pe rută, survolarea stației (relevment zero) și alte utilizări (linii de poziție). | dinspre stație, QDM reciproc, relevment zero, survolare, linie de poziție, VOR, NDB | 7 |

## Terms

- **VDF** (EN: VHF direction finder; VDF, VHF D/F) — sistem terestru care determină direcția semnalelor VHF-COM de la avion și o comunică controlorului ca relevment. → [01](01-2-dispozitivul-de-localizare-a-directiei-vhf-vdf.md)
- **QDM** (EN: magnetic bearing to station; QDM) — relevment magnetic către stație; capul de zbor spre stație în vânt zero. → [02](02-2-2-informatii-disponibile-de-la-adf.md)
- **QDR** (EN: magnetic bearing from station; QDR) — relevment magnetic de la stație, reciproca lui QDM. → [02](02-2-2-informatii-disponibile-de-la-adf.md)
- **QTE** (EN: true bearing from station; QTE) — relevment adevărat de la stație. → [02](02-2-2-informatii-disponibile-de-la-adf.md)
