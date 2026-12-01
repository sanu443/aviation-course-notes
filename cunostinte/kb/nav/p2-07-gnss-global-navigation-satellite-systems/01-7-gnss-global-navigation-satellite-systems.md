🧭 Path: [KB](../../../INDEX.md) › [Navigație](../INDEX.md) › [7.GNSS (Global Navigation Satellite Systems)](INDEX.md) › 7.GNSS (Global Navigation Satellite Systems)

> Sursă: `AR-NCN-ATO/AR-NCN-ATO.md` liniile 9105–9157 · 1 figuri

### 7.GNSS (Global Navigation Satellite Systems)

Dezvoltarea sistemelor de navigație spațiale a început în anii '50 prin implementarea sistemului USA Transit. Dezvoltarea generației prezente a început în anii '70 iar următoarea generație se află deja în dezvoltare. Se intenționează ca GNSS să înlocuiască toate stațiile terestre de radionavigație, dar, deși SUA susține că acest lucru este iminent, este puțin probabil să se întâmple în viitorul apropiat.

Sistemele din prezent au adus o nouă dimensiune preciziei sistemelor de navigație, această precizie fiind măsurată în metri, iar în anumite cazuri speciale, precizia poate fi sub un metru.

Sistemele operaționale GNSS din prezent sunt:

1. Sistemul Global de Poziționare NAVSTAR (GPS) operat de către SUA.
2. GLONASS (Global Orbiting Navigation Satellite System operat de Rusia).
3. LADGNSS (Local area differential GNSS) ce oferă precizie imbunătățită și integritate aeronavelor ce execută proceduri de apropiere
4. WADGNSS (Wide area differential GNSS)
5. Galileo operat de către Europa

![Illustration: Satellite constellation orbiting around the Earth.](../../../AR-NCN-ATO/09d1b2ee2224b66f0d5ad5f35664bb9e_img.jpg)

An illustration showing a constellation of satellites in multiple intersecting orbital paths around a central Earth. The satellites are depicted as small, detailed models with solar panels, and the orbits are shown as blue lines against a dark background.

Illustration: Satellite constellation orbiting around the Earth.

Fig. 16.1

#### 7.1 Sistemul Global de Poziționare (GPS)

GPS-ul este un mijloc de navigație foarte precis, folosit și în alte domenii decât aviație. Piloții VFR pot folosi de asemenea GPS-ul ca mijloc de navigație în zborul la vedere, pentru a deține informații referitoare la viteza aeronavei și la drumul acesteia deasupra solului, viteza vântului și distanță/timpul până la punctele intermediare sau până la destinație. GPS-ul este foarte precis, dar cum există posibilitatea ca sateliții să 'cadă', acesta nu trebuie

să reprezinte metoda de baza în navigație, ci doar una adițională.

În principiu, GPS-ul conține trei elemente:

- a. un element spațial, care este alcătuit dintr-o constelație de 21 de sateliți activi care execută o rotație completă la un interval de 12h, așezați pe 6 planuri, la o altitudine de 11.000 nm (21.300 km);
- b. o rețea de control a sateliților aflată la sol (stații de control + stații de monitorizare), responsabilă pentru control și precizie
- c. calculatoare/receptoare de navigație în aeronave, capabile de a recepționa și identifica semnalele de la sateliți la un anumit timp și loc.

##### Principiul de operare

Fiecare satelit transmite propriul său pachet de coduri pe frecvența 1575,42 MHz (pentru uz civil), de 1.000 de ori pe secundă. Satelitul emite permanent poziția sa și ora exactă UTC. Știind poziția exactă a satelitului la ora transmisiei, și apoi prin măsurarea timpului parcurs pentru ca pachetul de coduri să ajungă la receptor de la satelit, poate fi determinată distanța dintre satelit și receptor. Așezarea sateliților garantează funcționarea a cel puțin 4 sateliți la orice oră.

Fiecare pachet de date transmis conține o indicație precisă asupra timpului. Receptoarele GPS folosesc ceasuri exacte și software corespunzător pentru a fi sigure de poziție prin receptarea și procesarea datelor de la cel puțin 3 sateliți pentru o fixare bidimensională, și 4 sateliți pentru o fixare tridimensională, cum ar poziția la sol și altitudinea

Factorii care pot degrada semnalul GPS și astfel pot afecta precizia sunt:

- întârzierile la trecerea prin ionosferă și troposferă
- reflexia semnalului - intervine atunci când semnalul GPS este reflectat de clădiri înalte sau suprafețe dure înainte de a ajunge la receptor
- erori datorate ceasului receptorului - pot apărea erori minime datorate decalajului de timp deoarece ceasul incorporat al receptorului nu este atât de precis ca ceasurile atomice de la bordul sateliților GPS.
- erori orbitale - numite și erori efemeride, sunt datorate impreciziile dintre pozițiile raportate ale sateliților.
- numărul sateliților vizibili - precizia receptorului este cu atât mai mare, cu cât numărul de sateliți recepționați este mai mare
- geometria sateliților - reprezintă poziția relativă a sateliților la un moment dat; geometria ideală este atinsă atunci când sateliții se găsesc sub unghi cât mai mare unul față de celălalt, iar geometria nesatisfăcătoare apare atunci când sateliții se găsesc în linie sau sunt grupați.
