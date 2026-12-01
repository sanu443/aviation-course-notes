🧭 Path: [KB](../../../INDEX.md) › [Navigație](../INDEX.md) › 7.GNSS (Global Navigation Satellite Systems)

# 7.GNSS (Global Navigation Satellite Systems)

> Sursă: `AR-NCN-ATO/AR-NCN-ATO.md` liniile 9105–9215

**Summary:** GNSS: sisteme operaționale (GPS NAVSTAR, GLONASS, Galileo, LADGNSS, WADGNSS), GPS (segmente, constelație, frecvență, număr de sateliți pentru fixare 2D/3D, factori de degradare), Galileo (constelație, benzi, servicii), GLONASS, erori (efemeride, ceas, ionosferă, troposferă, GDOP).

## Key facts

- Navigația spațială a început în anii '50 cu sistemul american Transit; generația actuală a început în anii '70; GNSS e intenționat să înlocuiască toate stațiile terestre de radionavigație, dar textul spune că acest lucru e puțin probabil în viitorul apropiat; precizia se măsoară în metri, uneori sub un metru. → [01](01-7-gnss-global-navigation-satellite-systems.md)
- Sisteme GNSS operaționale enumerate: GPS NAVSTAR (SUA), GLONASS (Rusia), LADGNSS (local area differential GNSS, precizie și integritate îmbunătățite la apropieri), WADGNSS (wide area differential GNSS) și Galileo (Europa). → [01](01-7-gnss-global-navigation-satellite-systems.md)
- Piloții VFR pot folosi GPS ca mijloc de navigație la vedere (viteza și drumul deasupra solului, viteza vântului, distanța și timpul până la puncte intermediare sau destinație), dar, fiindcă sateliții pot „cădea”, GPS nu trebuie să fie metoda de bază, ci doar una adițională. → [01](01-7-gnss-global-navigation-satellite-systems.md)
- GPS are trei elemente: spațial (constelație de 21 sateliți activi pe 6 planuri, rotație completă la 12 h, altitudine 11.000 nm = 21.300 km); rețea de control la sol (stații de control și de monitorizare); receptoare/calculatoare de navigație în aeronave. → [01](01-7-gnss-global-navigation-satellite-systems.md)
- Fiecare satelit GPS emite un pachet de coduri pe 1575,42 MHz (uz civil) de 1.000 de ori pe secundă, cu poziția sa și ora exactă UTC; receptorul calculează distanța din timpul parcurs de semnal; așezarea garantează cel puțin 4 sateliți funcționali oricând. → [01](01-7-gnss-global-navigation-satellite-systems.md)
- Receptorul GPS are nevoie de date de la cel puțin 3 sateliți pentru fixare bidimensională (2D) și de la 4 sateliți pentru fixare tridimensională (3D: poziție la sol și altitudine). → [01](01-7-gnss-global-navigation-satellite-systems.md)
- Factori care degradează precizia GPS: întârzieri în ionosferă și troposferă; reflexia semnalului de clădiri înalte sau suprafețe dure; eroarea ceasului receptorului (mai puțin precis decât ceasurile atomice ale sateliților); erori orbitale (efemeride); numărul de sateliți vizibili (mai mulți = precizie mai bună). → [01](01-7-gnss-global-navigation-satellite-systems.md)
- Geometria sateliților: ideală când sateliții sunt sub unghi cât mai mare unul față de altul; nesatisfăcătoare când sunt în linie sau grupați. → [01](01-7-gnss-global-navigation-satellite-systems.md)
- Galileo este un GNSS european în curs de realizare, în primul rând civil, început de un consorțiu public-privat condus de UE și ESA; interconectat cu GPS/NAVSTAR și GLONASS; sistem de referință ETRS89; precizie orizontală și verticală de 1 metru; implementare prevăzută până în 2020; sistemul intermediar EGNOS acoperă majoritatea Europei și Africii de Nord. → [02](02-7-2-galileo.md)
- Constelația Galileo: 30 de sateliți pe trei orbite medii (MEO), câte 10 pe plan orbital înclinat la 56°, altitudine 23.222 km; fiecare satelit 675 kg, durată medie de funcționare peste 12 ani; în orice punct de pe glob sunt vizibili 6-8 sateliți. → [02](02-7-2-galileo.md)
- Galileo emite pe trei benzi cu polarizare circulară dreaptă (RHCP): E5 (1164-1215 MHz, purtătoare 1191.795 MHz, bandă 92.07 MHz), E6 (1260-1300 MHz, purtătoare 1278.750 MHz, bandă 40.92 MHz), L1 (1559-1591 MHz, purtătoare 1575.420 MHz, bandă 40.92 MHz). → [02](02-7-2-galileo.md)
- Servicii Galileo: Serviciul deschis (OS, gratuit, poziționare și sincronizare); siguranța vieții (SoL, pentru aviație și transport maritim, cu funcție de integritate care alertează la timp utilizatorii de scăderea preciziei); comercial (CS, două semnale suplimentare criptate); public reglementat (PRS, acces controlat, continuitate ridicată pentru urgențe, securitate, armată); căutare și salvare (SAR, legat de Cospas-Sarsat, retransmite semnalele balizelor de pericol). → [02](02-7-2-galileo.md)
- GLONASS este sistemul de navigație prin satelit început de URSS și continuat de Rusia, alternativă la GPS și Galileo, cu precizie comparabilă cu NAVSTAR-GPS; adăugarea GLONASS a crescut precizia și rapiditatea localizării în zone cu clădiri care blochează semnalul unor sateliți. → [02](02-7-2-galileo.md)
- Constelația GLONASS: orbită medie la 19.100 km altitudine, înclinare 64.8°, perioadă 11 h 15 min, trei planuri orbitale cu opt sateliți egal distanțați; orbita permite utilizarea la latitudini mari unde acoperirea GPS poate fi problematică. → [02](02-7-2-galileo.md)
- Textul afirmă că precizia GLONASS este de până la 2.8 m, iar a GPS de până la 30 cm [source unclear: contrazice afirmația că preciziile sunt comparabile]. → [02](02-7-2-galileo.md)
- Erori efemeride (poziția satelitului): cauzate de efectele gravitaționale ale Soarelui, Lunii, planetelor și de radiația solară; poziția sateliților se verifică la fiecare 12 ore și se corectează la nevoie; eroarea maximă permisă 2.5 m; ceasurile sateliților se verifică la cel puțin 12 ore. → [02](02-7-2-galileo.md)
- Propagarea ionosferică încetinește semnalul în funcție de nivelul de ionizare și de frecvență: cu cât frecvența e mai mare, cu atât întârzierea e mai mică; în troposferă, densitatea crescută și umiditatea relativă crescută reduc viteza de propagare. → [02](02-7-2-galileo.md)
- Diluția geometrică a preciziei (GDOP) înseamnă o întretăiere proastă a liniilor de poziție și apare când doi sateliți sunt prea aproape unul de altul; mișcarea aeronavei poate umbri parțial unul sau mai mulți sateliți. → [02](02-7-2-galileo.md)

## Leaves

| File | Covers | Keywords (RO / EN) | Fig. |
|---|---|---|---|
| [01-7-gnss-global-navigation-satellite-systems.md](01-7-gnss-global-navigation-satellite-systems.md) | GNSS: istoric și sisteme operaționale; GPS: utilizare VFR, cele trei elemente, principiul de operare, 2D/3D, factori de degradare a preciziei. | GNSS, GPS, NAVSTAR, GLONASS, LADGNSS, WADGNSS, sateliți, 1575,42 MHz, fixare 2D 3D, geometria sateliților, ionosferă, ceas receptor, constelație, 21 sateliți | 1 |
| [02-7-2-galileo.md](02-7-2-galileo.md) | Galileo (constelație, benzi E5/E6/L1, servicii OS, SoL, CS, PRS, SAR), GLONASS și erorile GNSS (efemeride, ceas, ionosferă, troposferă, GDOP, mișcarea aeronavei); bibliografie. | Galileo, EGNOS, ETRS89, OS, SoL, CS, PRS, SAR, Cospas-Sarsat, GLONASS, erori efemeride, GDOP, diluția preciziei, ionosfera, troposfera | 1 |

## Terms

- **GNSS** (EN: Global Navigation Satellite Systems; GNSS) — sisteme globale de navigație prin satelit (GPS, GLONASS, Galileo) → [01](01-7-gnss-global-navigation-satellite-systems.md)
- **fixare tridimensională** (EN: 3D fix) — poziție la sol și altitudine, obținută din semnale de la cel puțin 4 sateliți → [01](01-7-gnss-global-navigation-satellite-systems.md)
- **diluția geometrică a preciziei** (EN: geometric dilution of precision; GDOP) — întretăiere proastă a liniilor de poziție, când sateliții sunt prea aproape unul de altul → [02](02-7-2-galileo.md)
- **erori efemeride** (EN: ephemeris errors) — erori ale poziției raportate a satelitului, cauzate de gravitația Soarelui, Lunii, planetelor și de radiația solară → [02](02-7-2-galileo.md)
