🧭 Path: [KB](../../../INDEX.md) › [Meteorologie](../INDEX.md) › [11. Analiza de vreme și prognoză](INDEX.md) › 11.5.3. Mesajul Aeronautic TAF (Terminal Aerodrome Forecast)

> Sursă: `AR-NCM-ATO/AR-NCM-ATO.md` liniile 4437–4521 · 0 figuri

#### 11.5.3. Mesajul Aeronautic TAF (Terminal Aerodrome Forecast)

Mesajul TAF este o prognoză meteo de aviație. TAF-urile sunt emise de cel puțin patru ori pe zi, la fiecare șase ore, pentru aeroporturile de dimensiuni mai mari. Orele la care este emis acest tip de prognoză sunt: 0000, 0600, 1200 și 1800 UTC, și se aplică în general pentru o perioadă de 24 sau 30 de ore, și o zonă în aproximativ cinci mile terestre (8,0 km) (sau 5 mile marine (9,3 km) în Canada) pe o rază în jurul aeroportului. TAF-urile sunt emise la fiecare trei ore pentru aeroporturile militare și unele aeroporturi civile.

TAF-urile utilizează abrevieri similare cu rapoartele METAR. Sunt produse de un meteorolog aflat la sol. Din acest motiv, sunt mult mai puține locațiile ce oferă un mesaj TAF decât aeroporturile pentru care sunt disponibile METAR-uri. TAF-urile pot fi mai exacte decât Prognozele meteorologice numerice, deoarece iau în considerare efectele geografice locale, la scară mică.

Urmează un exemplu de TAF pentru 30 de ore, lansat pe 5 aprilie 2020 la 1730 UTC:

(în exemplu este un TAF pt 28 ore, apoi in explicatii unul de 30 ore)

##### **LROP 051730Z 0520/0624 23008KT 3SM -SHRA BKN020**

- FM052300 30006KT 5SM -SHRA OVC030
- PROB30 0604/0606 VRB20G35KT 1SM TSRA BKN015CB
- FM060600 25010KT 4SM -SHRA OVC050
- TEMPO 0608/0611 2SM -SHRA OVC030
- RMK NXT FCST BY 00Z =

**LROP** indică aeroportul căruia i se aplică prognoza (cod ICAO aeroport).

**051730Z** indică faptul că raportul a fost emis în data de 5 ale lunii la 1730 UTC (cunoscut și sub numele de Zulu, de unde și Z).

**0520/0624** indică faptul că raportul este valabil pe data de 5 de la ora 1800 UTC până la data de 6, ora 2400 UTC.

Prima linie reprezintă o reamintire a condiților meteo inițiale.

**23008KT** indică faptul că vântul va fi din 230 ° ( direcție adevărată) cu 8 noduri (9 mph; 4 m/s).

**3SM -SHRA BKN020** indică faptul că vizibilitatea va fi de 5 km cu ploi scurte (SHRA=shower rain), cu un plafon cu „spărturi” (între 5/8 și 7/8 din cer acoperit ) la 2.000 de picioare (600 m) deasupra nivelului solului (AGL).

Fiecare linie care începe cu **FM** indică o schimbare rapidă a vremii într-o perioadă mai scurtă de o oră.

**FM052300** indică următoarea perioadă care durează de la (FM) ziua 6 la 2300 UTC la ziua a 6-a la 0600 UTC (timpul efectiv pe următoarea linie FM). Restul liniei are o formatare similară cu celelalte linii de prognoză: vânt de 30006KT de la 300° la 6 noduri (11 km / h; 6,9 mph), vizibilitate 5 mile (8 km), averse de ploaie ușoară SHRA, **OVC030** nori la 3.000 de metri (900 m).

**PROB30** indică o probabilitate de 30% a următoarelor condiții să existe între ziua 6 în intervalul orar 0400 UTC și 0600 UTC: Vânt **VRB20G35KT** cu direcție variabilă la 20 de noduri (35 km / h; 25 mph) cu rafale de până la 35 de noduri (65 km / h; 40 mph), 1SM vizibilitate 1 mile (1,6 km), furtuni **TSRA** și ploi, **BKN015CB** nori Cumulonimbus la 1.500 picioare (450 m).

**FM060600** indică faptul că următoarea perioadă durează de pe data de 6 la 0600 UTC până la 2400 UTC (sfârșitul perioadei de prognoză, deoarece nu există următoarea linie FM): 25010KT vânt de 250 ° la 10 noduri (20 km / h; 10 mph),

Vizibilitate **4SM** 4,5 mile (6,5 km), -SHRA averse ploaie ușoară, OVC050 înnorat la 1.500 m.

**TEMPO** înseamnă că aceste condiții sunt înlocuite temporar între 0800 UTC și 1100 UTC cu: vizibilitate 2SM 2 mile mile (3 km), **-SHRA** ploi ușoare, **OVC030** înnorat la 3.000 m (900 m). (Viteza vântului rămâne aceeași deoarece nu este menționată.)

Linia finală este pentru erate, comentarii și observații.

**RMK NXT FCST BY 00Z** indică o observație că următoarea prognoză va fi emisă la ora UTC 0000.

### 11.6. Disponibilitatea rapoartelor de la sol pentru vântul de suprafață, forfecarea vântului, vizibilitate

În mesajele METAR și SPECI, când condițiile locale o permit, trebuie să fie raportate informațiile cu privire la forfecarea vântului. Condițiile locale menționate anterior cuprind cazurile de forfecare a vântului de natură persistentă care pot fi legate de inversiuni de temperatură la joasă înălțime sau de topografie locală, dar ele nu sunt neapărat limitate la aceste cazuri.

În mesajele METAR și SPECI trebuie să fie incluse următoarele informații ca informații suplimentare:

- informațiile asupra temperaturii suprafeței mării și asupra stării marii de la stațiile meteorologice aeronautice situate pe platformele marine în scopul deservirii operațiunilor de zbor cu elicoptere;
- informațiile despre starea pistei furnizate de către administrația aeroportului;

Aceste abrevieri, coduri, utilizate în mesajele meteorologice se regăsesc în documentația: PIAC-CMA, potrivit documentului OMM nr. 306, Manualul de coduri, volumul I.1, partea A - Coduri alfanumerice, Tabelele de cod 0366, 0519, 0919 și 1079.

### 11.7. Raportarea informațiilor meteorologice de la sisteme automate de observare

Mesajele METAR și SPECI de la sisteme automate de observare meteorologică trebuie să fie emise numai în intervalul de timp în care aerodromul nu este operațional. Aceste mesaje METAR și SPECI automate trebuie să fie identificate prin cuvântul de cod "AUTO".

În mesajele METAR și SPECI automate vântul la suprafață, RVR-ul, temperatura aerului, temperatura punctului de rouă și presiunea atmosferică trebuie să fie raportate în conformitate cu prevederile corespunzătoare menționate anterior.

### 11.8. Glosar Termeni

**SIGMET** : abrevierea provine de la "Significant Meteorological Information", este un buletin meteorologic ce conține informații cu privire la situații meteo ce pot periclita siguranța aeronavei cât și a echipajului. Acesta este de 2 tipuri: convectiv și neconvectiv.

**AIRMET**: prognoza meteo ce provine de la **Airmen's Meteorological Information** reprezintă o descriere concisă a situației meteo de pe ruta ce urmează să fie parcursă. Prin comparație cu SIGMET, AIRMET prognozează fenomenele meteo mai puțin severe precum vânt de 60 km/h sau vizibilitate redusă.

**METAR**: mesaj de observație meteorologică pentru aviație, conținând indicativul de amplasare al stației, ora când se face observația, direcția de unde bate vântul, variabilitatea direcției și intensitatea vântului, vizibilitatea minimă, vizibilitatea maximă și direcția față de pistă, vizibilitatea de-a lungul pistei, întinderea totală a stratului de nori, temperatura la sol și temperatura punctului de rouă, presiunea, fenomenul forfecării vântului, previziuni.

**VOLMET**: reprezintă informații meteorologice pentru aeronavele în zbor și se realizează prin emisiune radio cu caracter continuu și repetitiv, conținând, după caz, mesaje actuale METAR, SPECI, TAF și SIGMET.

**SPECI** : Mesajele regulate și speciale de observații meteorologice difuzate pe plan local.

**OACI**: Organización de Aviación Civil Internacional
