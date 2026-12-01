🧭 Path: [KB](../../../INDEX.md) › [Navigație](../INDEX.md) › [3. NDB/ADF](INDEX.md) › Zborul de apropiere în condiții de vânt lateral

> Sursă: `AR-NCN-ATO/AR-NCN-ATO.md` liniile 7015–7188 · 5 figuri

##### Zborul de apropiere în condiții de vânt lateral

Fără o corecție a derivei luată în calcul de către pilot și avionul indreptându-se către NDB în așa fel încât acul ADF indică un gisment de 000, orice vânt lateral va cauza devierea

avionului de la drum.

În Figura 12.15, vântul, cu o componentă din nord, a deviat avionul în dreapta drumului. Acest lucru este indicat de acul ADF care începe să se miste către partea stângă a cadranului. Pentru a reveni la drum, avionul trebuie virat către stânga, mai exact către direcția spre care se îndreaptă acul.

Dacă pilotul virează către stânga, gisment 000 pentru a 'pune' NDB pe direcția 'botului' avionului, apoi, după un interval scurt, va fi din nou deviat în dreapta drumului, și acul ADF se va deplasa în partea stângă a 'botului'. Va fi nevoie astfel de un viraj suplimentar - procesul va trebui să fie repetat.

În acest fel, linia drumului real (TMG = track made good) către NDB va fi curbată, avionul apropiindu-se până la urmă de HDG către NDB, aproximativ 'în vânt', și va fi parcursă o distanță mai mare comparată cu cea directă. Aceste metode relativ ineficiente de a ajunge deasupra NDB sunt cunoscute sub numele de '*curba câinelui*' (având NDB setat pe 'botul' avionului). Nu este o procedură indicată. Piloții profesionști o folosesc foarte rar.

*Cu o corecție exactă a derivei* efectuată de pilot - o procedură mult mai bună decât precedenta este *zborul direct către NDB* prin luarea unui HDG în vânt și calcularea unui unghi de corecție a vântului (WCA - wind correction angle) pentru a contracara deriva. Dacă într-adevăr 5° este WCA corect, avionul se înscrie pe un drum 096°M direct către NDB prin luarea unui cap magnetic 091.

![Technical illustration: Aircraft flight path and instrument readings between two time points.](../../../AR-NCN-ATO/623feecbd1d66ea35a128030719ad30c_img.jpg)

The diagram illustrates the flight path of an aircraft between two time points, showing the aircraft's position, the flight path line, and the instrument readings on the aircraft's airspeed indicator and altimeter.

**Time 0715**  
MH 096  
RB 000  
QDM 096

**Time 0725**  
MH 096  
RB 357 (i.e. -3)  
QDM 093

The aircraft at 0715 is on a solid line labeled QDM 096. The aircraft at 0725 is on a dashed line labeled QDM 093, which is offset from the first line. The instruments show the change in altitude (RB) and airspeed (MH) between the two points.

0960 MH  
270  
150 000  
060  
QDM 096

0960 MH  
270  
150 000  
060  
357  
QDM 093

NDB

Technical illustration: Aircraft flight path and instrument readings between two time points.

Fig.12.14

![Technical illustration: Comparison of aircraft homing and tracking flight paths and instrument displays.](../../../AR-NCN-ATO/b6b9a551526c85203f6b1a4664d490ab_img.jpg)

The diagram illustrates two scenarios: **Homing** and **Tracking**.

**Homing Scenario:**

- Four aircraft are shown flying towards a Non-Directional Beacon (NDB).
- The aircraft are turning towards the NDB.
- The aircraft's instruments show: MH 091, RB 005, and QDM 096.
- The heading is 091° and the bearing is 005°.
- The time is 0715.

**Tracking Scenario:**

- Four aircraft are flying in a straight line towards the NDB.
- The aircraft are not turning.
- The aircraft's instruments show: MH 091, RB 005, and QDM 096.
- The heading is 091° and the bearing is 005°.
- The time is 0725.
- The formula is given:  $QDM = MH + RB$ .

**Instrument Readings:**

|      |      |
|------|------|
| Time | 0715 |
| MH   | 091  |
| RB   | 005  |
| QDM  | 096  |

|      |                     |
|------|---------------------|
| Time | 0725                |
| MH   | 091                 |
| RB   | 005                 |
| QDM  | 096 (QDM = MH + RB) |

Technical illustration: Comparison of aircraft homing and tracking flight paths and instrument displays.

Fig.12.15

Vânturi diferite necesită unghiuri de corecție diferite.

Un avion se află pe drum (TR) atunci când gismentul este egal și opus cu diferența dintre capul magnetic real și drumul dorit. Acest aspect este ilustrat în Fig. 12.16. În fiecare situație, avionul se află pe drumul dorit de  $010^{\circ}\text{M}$ , dar folosind un WCA diferit pentru a contracara deriva în condiții diferte de vânt.

Dacă efectul exact al vântului nu este cunoscut, atunci folosiți un WCA estimat din informații disponibile de la un WCA inițial. Pentru același vânt lateral, avioanele mai lente vor lua în considerare un WCA mai mare decât la avioanele mai rapide.

![Technical illustration: Four-step aircraft flight path and heading display relative to desired track 010.](../../../AR-NCN-ATO/2576306a75b1ca6180aa172236c1ca07_img.jpg)

The diagram illustrates four sequential stages of an aircraft's flight path and heading display, showing the relationship between the desired track and the aircraft's orientation.

- Stage 1:** Aircraft is at the bottom left. The desired track 010 is a red line pointing towards the top. The heading display shows MH 002 and RB 008. Wind vector (W/V) is to the left. The caption is "MH minus 8, RB plus 8".
- Stage 2:** Aircraft is at the bottom center. The desired track 010 is a red line pointing towards the top. The heading display shows MH 006 and RB 004. Wind vector (W/V) is to the left. The caption is "MH minus 4, RB plus 4".
- Stage 3:** Aircraft is at the bottom right. The desired track 010 is a red line pointing towards the top. The heading display shows MH 010 and RB 000(360). Wind vector (W/V) is to the left. The caption is "MH 0, RB 0".
- Stage 4:** Aircraft is at the bottom right, tilted. The desired track 010 is a red line pointing towards the top. The heading display shows MH 030 and RB -020(340). Wind vector (W/V) is to the left. The caption is "MH plus 20, RB minus 20".

Detailed description: The diagram shows four stages of an aircraft's flight path. In each stage, a red line represents the "Desired track 010". The aircraft's heading is shown on a circular display with "MH" and "RB" values. A blue arrow indicates the "W/V" (wind vector). The captions at the bottom describe the relationship between MH and RB.

| Stage | MH      | RB       |
|-------|---------|----------|
| 1     | minus 8 | plus 8   |
| 2     | minus 4 | plus 4   |
| 3     | 0       | 0        |
| 4     | plus 20 | minus 20 |

Technical illustration: Four-step aircraft flight path and heading display relative to desired track 010.

Fig.12.16

Este posibil ca efectul vântului să se schimbe pe măsură ce vă aflați pe drum (TR) spre NDB, așadar ajustări regulate ale capului pot fi necesare. Acest lucru sepoate întâmpla în timp ce un avion coboară folosind NDB ca mijloc de navigație, datorită variațiilor vitezei vântului și vitezei adevărate, TAS.

*Cu o corecție greșită a derivei* efectuată de pilot, avionul se va deplasa de la drumul dorit, adica QDM (drumul magnetic către NDB) se va schimba. Dacă se zboara constant și rectiliniu, acest lucru va deveni evident printr-o schimbare treptată a gismentului, acul ADF mișcându-se către stânga sau dreapta în josul cadranului.

Să presupunem, spre exemplu, ca pilotul ia un cap cu o corecție a vântului de 5° către stânga pentru a contacara efectul vântului din aceeași parte. Dacă efectul acestuia se dovedeste a fi mai puțin decât preconizat, atunci avionul se va deplasa treptat în stânga drumului dorit către NDB, iar QDM va crește gradual. Indicațiile tipice din cabină ar putea fi

![Technical illustration: Aircraft navigation and heading calculation diagram showing W/V and NDB approach.](../../../AR-NCN-ATO/f98ddc2253ad41b4130f6042e77f1460_img.jpg)

The diagram illustrates the process of calculating a heading (QDM) for an aircraft approaching a Non-Directional Beacon (NDB). It shows two stages of the flight path:

- Time 0715:** The aircraft is at an estimated WCA (West Course and Altitude) heading of 091. The airspeed indicator shows MH 091, RB 005, and QDM 096. A dashed line represents the flight path towards the NDB.
- Time 0725:** The aircraft has turned to a constant heading of 091. The airspeed indicator now shows MH 091, RB 008, and QDM 099 ( $QDM = MH + RB$ ). A dashed line shows the new flight path towards the NDB.

Key labels and values are provided:

- Time: 0715, 0725
- MH: 091, 091
- RB: 005, 008
- QDM: 096, 099 ( $QDM = MH + RB$ )
- W/V: Wind vector
- Constant heading: 091
- Estimated WCA: 091
- RB 005
- RB 008 & increasing
- QDM 096
- QDM 099
- NDB: Non-Directional Beacon

*Angles not to scale*

Technical illustration: Aircraft navigation and heading calculation diagram showing W/V and NDB approach.

Fig.12.17

Atunci când varful acului ADF 'cade' către dreapta, indică necesitatea unui viraj către dreapta. În mod contrar, când acul 'cade' către stânga indică necesitatea unui viraj către stânga. Gradul fiecărui viraj de corecție depinde de gradul devierii de la drum.

*Notă:* Aveți grijă la terminologie. *Derivă (drift)* este unghiul dintre cap (HDG) și linia drumului real (TMG = track made good), care poate să nu fie linia drumului dorit. *Unghiul de corecție a vântului (WCA)* calculat precis va contracara orice derivă, și linia drumului real va fi linia drumului obligat, acesta fiind de fapt scopul navigației

![Technical illustration: Aircraft navigation showing drift, heading direction, and track made good.](../../../AR-NCN-ATO/17e0c0ae0c4cb562e192cbde7642a209_img.jpg)

The diagram illustrates an aircraft's flight path. A dashed line represents the 'Desired track'. The aircraft's current heading is indicated by a blue arrow labeled 'HDG' and 'Drift'. The actual flight path, labeled 'Track made good (TMG)', is shown as a solid brown arrow. The angle between the desired track and the track made good is labeled 'Drift'. A second aircraft is shown at a later position, with its heading (HDG) and drift (Drift) indicated. A 'TMG' (Track Made Good) arrow is also shown for this position. A 'NDP' (Navigation Display Panel) is shown at the bottom right.

HDG  
Drift  
Track made good  
(TMG)  
Desired track  
Drift  
HDG  
TMG  
NDP

Technical illustration: Aircraft navigation showing drift, heading direction, and track made good.

Fig.12.18
