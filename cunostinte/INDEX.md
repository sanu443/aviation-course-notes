# Bază de cunoștințe — curs de pilot (PPL) și manual ICP Savannah

12 cursuri, 486 fișiere mici, 788 termeni. Regulile de utilizare sunt în [AGENTS.md](AGENTS.md). Cea mai rapidă cale: `python tools/kb.py ask "întrebarea"`.

## Cursuri

| Cod | Curs | Subiecte |
|---|---|---|
| `cga` | [Cunoașterea generală a aeronavei](kb/cga/INDEX.md) | Celula, materiale, ampenaj, tren de aterizare, motor cu piston și sistemele lui, elice, sisteme electrice și hidraulice, instrumente de bord, busolă, giroscoape. |
| `com` | [Comunicații](kb/com/INDEX.md) | Radiotelefonie VFR: frazeologie, alfabet și cifre, coduri Q, urgență și pericol, pierderea comunicațiilor, interceptare, propagarea undelor. |
| `la` | [Legislație aeriană](kb/la/INDEX.md) | Convenția de la Chicago și anexele 1, 2, 7, 8, 11, 12, 14, 15: licențe, regulile aerului, spațiu aerian, aerodromuri, AIS, căutare-salvare; ultraușoare în România. |
| `met` | [Meteorologie](kb/met/INDEX.md) | Atmosferă, presiune, temperatură, vânt, nori, fronturi, givraj, oraje, altimetrie, METAR/TAF, SIGMET/AIRMET. |
| `nav` | [Navigație](kb/nav/INDEX.md) | Partea 1 (p1): Pământ, timp, magnetism, hărți, calculator de navigație, navigație VFR. Partea 2 (p2): VDF, NDB/ADF, VOR, DME, radar, GNSS. |
| `po` | [Proceduri operaționale](kb/po/INDEX.md) | Proceduri operaționale: definiții (INCERFA, ALERFA, DETRESFA), MEL, păsări, foc și fum, extinctoare, zgomot, incursiuni pe pistă, marcaje și lumini, microrafale, turbulența de siaj, aterizare de urgență, veste, oxigen, piste contaminate. |
| `ppz` | [Performanțe de zbor și planificarea zborului](kb/ppz/INDEX.md) | Masă și centraj, performanțe la decolare/urcare/aterizare, planificarea zborului (combustibil, NOTAM, AIP, plan de zbor, meteo, givraj). |
| `pu` | [Performanțe umane](kb/pu/INDEX.md) | Factori umani: hipoxie, oxigen, vedere, auz, dezorientare, igienă, procesarea informației, decizii, stres. |
| `pz` | [Principiile zborului](kb/pz/INDEX.md) | Aerodinamică: portanță, rezistență, elice, stabilitate, comenzi, zbor orizontal, urcare, coborâre, viraj, viteză limită, vrie. |
| `savannah` | [ICP Savannah – manual de zbor (EN)](kb/savannah/INDEX.md) | Manual de zbor ICP Savannah-S (în engleză): viteze și limite, sisteme, centraj, performanțe, urgențe, proceduri normale. |
| `ulm` | [Completări pentru examenul ULM](kb/ulm/INDEX.md) | Ce cere examenul ULM și cursurile nu conțin: Codul Aerian, autogir, motodeltaplan, motoparapantă, prim ajutor, plan de zbor ULM. Fiecare afirmație spune sursa: [examen], [curs], [general]. |
| `chest` | [Chestionare de examen ULM](kb/chest/INDEX.md) | Întrebări-grilă de examen (170, cu răspunsul corect) pentru licența de pilot ULM, pe 9 materii; Aeroclubul României, ediția 2021. |

## Unde caut? (subiecte din mai multe cursuri)

| Subiect | Mergi la |
|---|---|
| Altimeter settings QNH / QFE / QNE, flight levels / calaj altimetric | [met altimetry](kb/met/10-altimetrie/INDEX.md) · [cga instruments](kb/cga/09-instrumentele-aeronavei/INDEX.md) |
| Carburettor icing, airframe icing / givraj | [met icing](kb/met/07-givrajul/INDEX.md) · [cga engine](kb/cga/06-motoare-prezentare-generala/INDEX.md) · [ppz planning](kb/ppz/03-planificarea-zborului/INDEX.md) · [po de-icing](kb/po/02-proceduri-operationale-speciale/INDEX.md) |
| Magnetic compass, variation, deviation / busolă, declinație, deviație | [nav magnetism](kb/nav/p1-04-directii-magnetism-si-busola-magnetica/INDEX.md) · [cga compass](kb/cga/10-magnetism-si-busole/INDEX.md) |
| Propeller / elicea | [cga construction, pitch control](kb/cga/07-elicea/INDEX.md) · [pz aerodynamics](kb/pz/06-elicea-avionului/INDEX.md) |
| Flight controls, flaps, trim / comenzi, flaps, compensator | [cga structure](kb/cga/04-ampenajul/INDEX.md) · [pz aerodynamics](kb/pz/08-comenzile-aeronavei/INDEX.md) |
| CG, mass and balance / centraj | [ppz method](kb/ppz/01-incarcare-si-centraj/INDEX.md) · [pz stability effect](kb/pz/07-echilibrul-avionului/INDEX.md) · [Savannah limits](kb/savannah/04-weight-and-balance/INDEX.md) |
| Stall and spin / pierdere de viteză, angajare, vrie | [pz stall](kb/pz/13-viteza-limita/INDEX.md) · [Savannah speeds](kb/savannah/03-operating-limitations/INDEX.md) |
| Distress, urgency, lost communications / MAYDAY, PAN PAN, pierderea comunicațiilor | [com procedures](kb/com/03-proceduri-radio-in-situatii-speciale/INDEX.md) · [Savannah emergencies](kb/savannah/06-emergency-procedures/INDEX.md) |
| Interception of aircraft / interceptare | [com signals](kb/com/03-proceduri-radio-in-situatii-speciale/INDEX.md) · [la rules of the air](kb/la/p1-05-anexa-2-la-conventia-aviatiei-civile-int/INDEX.md) |
| Airspace classes, ATS, flight information / clase de spațiu aerian | [la Annex 11](kb/la/p1-08-anexa-11-la-conventia-aviatei-civile-int/INDEX.md) · [la Annex 2 (VFR minima)](kb/la/p1-05-anexa-2-la-conventia-aviatiei-civile-int/INDEX.md) |
| Right of way, lights, VFR rules / reguli de prioritate | [la Annex 2](kb/la/p1-05-anexa-2-la-conventia-aviatiei-civile-int/INDEX.md) |
| Flight plan, NOTAM, AIP, fuel planning / plan de zbor, combustibil | [ppz planning](kb/ppz/03-planificarea-zborului/INDEX.md) · [la Annex 15 AIS](kb/la/p1-09-anexa-15-la-conventia-aviatiei-civile-in/INDEX.md) |
| METAR, TAF, weather charts / analiză și prognoză | [met analysis and forecast](kb/met/11-analiza-de-vreme-si-prognoza/INDEX.md) · [met SIGMET/VOLMET](kb/met/12-emisiuni-radio-meteorologice-pentru-avia/INDEX.md) |
| Aerodrome markings, lights, runway distances (TORA, TODA) / aerodromuri | [la Annex 14](kb/la/p1-10-anexa-14-la-conventia-aviatiei-civile-in/INDEX.md) · [po markings and lights](kb/po/06-marcaje-si-semnale/INDEX.md) · [ppz performance](kb/ppz/02-performante/INDEX.md) |
| Radio wave propagation / propagarea undelor radio | [com](kb/com/04-principii-de-propagare-a-undelor-radio/INDEX.md) · [nav](kb/nav/p2-01-teoria-propagarii-undelor-radio/INDEX.md) |
| Transponder, squawk 7700/7600/7500, SSR radar | [nav radar](kb/nav/p2-06-radarul/INDEX.md) · [com special situations](kb/com/03-proceduri-radio-in-situatii-speciale/INDEX.md) |
| Licences, medical certificate, PPL / licențe, certificat medical | [la Annex 1](kb/la/p1-03-anexa-1-la-conventia-de-la-chicago-licen/INDEX.md) · [la Romanian licensing](kb/la/p2-02-licentierea-personalului-aeronautic-civi/INDEX.md) · [pu medical](kb/pu/02-obtinerea-unui-certificat-medical/INDEX.md) |
| Hypoxia, hyperventilation, oxygen / hipoxie | [pu pressure](kb/pu/03-efectele-presiunii-partiale/INDEX.md) · [pu oxygen](kb/pu/04-oxigenul/INDEX.md) · [po oxygen equipment](kb/po/10-proceduri-privind-utilizarea-echipamentu/INDEX.md) |
| Spatial disorientation, illusions, vestibular system / dezorientare | [pu hearing and balance](kb/pu/06-auzul/INDEX.md) · [pu vision](kb/pu/05-vederea/INDEX.md) |
| Take-off and landing distance, factors / distanța de decolare și aterizare | [ppz performance](kb/ppz/02-performante/INDEX.md) · [Savannah performance](kb/savannah/05-performance/INDEX.md) |
| ISA, atmosphere / atmosfera standard | [met atmosphere](kb/met/01-atmosfera/INDEX.md) · [pu atmosphere](kb/pu/01-concepte/INDEX.md) |
| Wake turbulence / turbulența de siaj | [po wake turbulence](kb/po/08-turbulenta-de-siaj/INDEX.md) |
| Wind shear, microburst / vânt de forfecare, microrafale | [po microburst](kb/po/07-microrafale-microburst-si-curentii-de-fo/INDEX.md) · [met wind](kb/met/04-presiunea-si-vantul/INDEX.md) · [met thunderstorms](kb/met/08-oraje/INDEX.md) |
| Fire, smoke, extinguishers / incendiu, fum, extinctoare | [po fire and smoke](kb/po/03-foc-sau-fum/INDEX.md) · [Savannah emergencies](kb/savannah/06-emergency-procedures/INDEX.md) |
| Emergency and precautionary landing, evacuation / aterizare de urgență și preventivă | [po emergency landing](kb/po/09-aterizarea-de-urgenta-si-aterizarea-prev/INDEX.md) · [po life jackets, rafts](kb/po/10-proceduri-privind-utilizarea-echipamentu/INDEX.md) · [Savannah emergencies](kb/savannah/06-emergency-procedures/INDEX.md) |
| Runway incursion, runway confusion, taxiing / incursiuni pe pistă, rulaj | [po runway safety](kb/po/05-incursiuni-neautorizate-la-pista/INDEX.md) |
| Contaminated runway, braking action / pistă contaminată, frânare | [po contaminated runways](kb/po/11-contaminarea-pistelor/INDEX.md) |
| Gyroscopic instruments / instrumente giroscopice | [cga gyros](kb/cga/11-instrumente-giroscopice/INDEX.md) |

## Alte intrări

- [Glosar A–Z](kb/GLOSSARY.md) · [Listă de căutare fără diacritice](kb/CAUTARE.md) (numai cu grep) · figuri: `kb/<curs>/FIGURES.md`
- Întreținere: [tools/README.md](tools/README.md)
