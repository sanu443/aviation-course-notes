🧭 Path: [KB](../../../INDEX.md) › [Navigație](../INDEX.md) › [9. Calculatorul de navigație](INDEX.md) › 9.8 Calculul vitezei vântului

> Sursă: `AR-NCN-ATO/AR-NCN-ATO.md` liniile 5082–5277 · 6 figuri

#### 9.8 Calculul vitezei vântului

Un pilot trebuie să cunoască dacă vântul va afecta aeronava în timpul zborului la un anumit nivel. Această informație este disponibilă în prognozele meteorologice, dar problema acestor prognoze este suprafață acoperită și valabilitatea întinsă de-a lungul câtorva ore. În consecință, ele pot fi numai un ghid general asupra unei anumite zone. Dacă se dorește găsirea exactă a vântului care vă va afecta pe dumneavoastră la nivel local în momentul de față, calculatorul de navigație este instrumentul potrivit.

![Technical illustration: Annotated diagram of an airspeed indicator slide and its components.](../../../AR-NCN-ATO/3f2ccb513ccdda4c3e19aea59f7f6215_img.jpg)

The diagram illustrates the high-speed side of an airspeed indicator slide, showing various components and their functions. The slide features a circular plate with a grommet, a true index, a drift scale, and a compass rose with a transparent cover. A slide or card is shown with a center line and track or drift lines. Speed circles are also indicated. The slide includes a table of correction factors for TAS and a formula for calculating true heading (TH).

**F CORRECTION FACTORS FOR TAS**

| PRESS,<br>ALT FEET | 200 | 250 | 300 | 350 | 400 | 450 | 500 | 550 |
|--------------------|-----|-----|-----|-----|-----|-----|-----|-----|
| 10,000             | 1.0 | 1.0 | .99 | .99 | .98 | .98 | .97 | .97 |
| 20,000             | .99 | .98 | .97 | .97 | .96 | .95 | .94 | .93 |
| 30,000             | .97 | .96 | .95 | .94 | .92 | .91 | .90 | .89 |
| 40,000             | .96 | .94 | .92 | .90 | .88 | .87 | .87 | .86 |
| 50,000             | .93 | .90 | .87 | .86 | .84 | .84 | .84 | .84 |

THE CALIBRATED AIRSPEED AND PRESSURE ARE TO BE USED TO OBTAIN F FACTOR. MULTIPLY F FACTOR AS OBTAINED WITH COMPUTER TO OBTAIN TAS CORRECTED FOR COMPRESSIBILITY.

**DIRECTIONS**

VAR. WEST/WCA RIGHT

**TRUE INDEX**

**Compass rose with transparent**

**Circular plate**

**Grommet on plate**

**Slide or card**

**Center line**

**Track or drift lines**

**Speed circles**

**Frames**

**True index**

**Drift scale**

**High speed side of slide**

$TH = TC + \text{Drift Left} - \text{Drift Right}$

$TH = MH + \text{Var. East} - \text{Var. West}$

$MH = TH + \text{Var. West} - \text{Var. East}$

$TC = TH + \text{Drift Left} - \text{Drift Right}$

Technical illustration: Annotated diagram of an airspeed indicator slide and its components.

Fig.8.35

Să luăm următoarea situație ca exemplu:

Zburați pe capul  $060^{\circ}\text{T}$  la TAS = 140 kt, pentru a urma un traiect planificat.

![Technical illustration: Vector diagram of an airplane's velocity and heading.](../../../AR-NCN-ATO/235f4d3bfb16ff9c2ab5776a240248a8_img.jpg)

A technical diagram showing a vector representing the velocity of an airplane. The vector starts at a red dot labeled 'A' and points towards the upper right. A vertical arrow points upwards, labeled 'N'. The angle between the vertical arrow and the velocity vector is marked as  $060^\circ$ . The velocity vector is labeled '140 knots' with an arrowhead. A small airplane icon is positioned at the starting point 'A'.

N

140 knots

$060^\circ$

A

Technical illustration: Vector diagram of an airplane's velocity and heading.

Fig.8.36

Odată aflați în zbor, vă indreptați către punctul B, aproximativ la 20 minute după ce ați trecut de verticala unui reper terestru A.

Măsurați unghiul drumului de la A la B pe hartă și aflați că este  $065^{\circ}\text{T}$ . Măsurați de asemenea și distanța dintre cele două puncte și găsiți că are valoarea de 40 mile nautice. Dacă ați zburat 40nm în 20 minute, atunci viteza dumneavoastră față de sol trebuie să fie 120 kt.

Cunoașteți, deci, următoarele:

**Capul =  $060^{\circ}\text{T}$**

**TAS = 140 kt**

**Drumul =  $065^{\circ}\text{T}$**

**Viteza față de sol = 120 kt**

Triungiul vitezelor va arăta astfel:

![Technical illustration: Vector addition diagram of aircraft velocity and wind velocity.](../../../AR-NCN-ATO/aa39f51ba214496042ee3e2ce4ecee80_img.jpg)

A technical diagram illustrating the addition of two velocity vectors. A vertical arrow points upwards, labeled 'N'. From a point 'A' (represented by a small airplane), a vector points towards point 'B' (a red dot on a line). The angle between the vertical 'N' axis and the vector to 'B' is labeled '065°'. The angle between the vertical 'N' axis and the vector from 'A' is labeled '060°'. The vector from 'A' to 'B' is labeled '140 knots' and the vector from 'A' is labeled '120 knots'.

N

065°

140 knots

B

060°

120 knots

A

Technical illustration: Vector addition diagram of aircraft velocity and wind velocity.

Fig.8.37

Cât este viteza vântului?

Pe calculatorul de navigație, se setează capul  $060^\circ$  pe indicele capului iar TAS de 120 kt funcție de punctul albastru, Acesta reprezintă punctul vântului.

![A close-up of a navigational compass showing a plotted course. The compass face is marked with True Heading, Var East, Var West, and Drift Port/Starb. A grid is overlaid with a red line and several red arrows, indicating a course of approximately 240 degrees True Heading.](../../../AR-NCN-ATO/64130f3a77194eaed333d35d60b9d293_img.jpg)

A close-up of a navigational compass. The dial is marked with True Heading, Var East, Var West, and Drift Port/Starb. A grid is overlaid with a red line and several red arrows, indicating a course of approximately 240 degrees True Heading.

A close-up of a navigational compass showing a plotted course. The compass face is marked with True Heading, Var East, Var West, and Drift Port/Starb. A grid is overlaid with a red line and several red arrows, indicating a course of approximately 240 degrees True Heading.

Fig.8.38

Tringhiul vitezelor va arăta sub această formă. În continuare va trebui să măsurăm vântul.

![Technical illustration: Oxford navigation chart with a magnified view of the Var. East scale.](../../../AR-NCN-ATO/89512288f8cfc824238c7ea27085a95d_img.jpg)

A technical illustration of an Oxford navigation chart. The chart features a grid with degrees and a compass rose. A red circle highlights the 'VAR. EAST' scale on the left side, showing a reading of approximately 35 degrees. A dashed purple line points from the 'TRUE HEADING' at the top to a red 'X' mark on the chart. A solid red line with arrows points from the 'X' mark down to the center of the chart. The chart is labeled 'OXFORD' at the bottom.

TRUE HEADING

VAR. EAST

VAR. WEST

DRIFT STBD

NE

SE

S

SW

OXFORD

0 30 40 50 60 70 80 90 100 110 120 130 140 150 160 170 180 190 200 210 220 230 240 250 260 270 280 290 300 310 320 330 340 350 360

15 10 5 0 5 10 15 20 25 30 35 40 45 50 55 60 65 70 75 80 85 90 95 100 105 110 115 120 125 130 135 140 145 150 155 160 165 170 175 180 185 190 195 200 205 210 215 220 225 230 235 240 245 250 255 260 265 270 275 280 285 290 295 300 305 310 315 320 325 330 335 340 345 350 355 360

40 50 60 70 80 90 100 110 120 130 140 150 160 170 180 190 200 210 220 230 240 250 260 270 280 290 300 310 320 330 340 350 360

15 10 5 0 5 10 15 20 25 30 35 40 45 50 55 60 65 70 75 80 85 90 95 100 105 110 115 120 125 130 135 140 145 150 155 160 165 170 175 180 185 190 195 200 205 210 215 220 225 230 235 240 245 250 255 260 265 270 275 280 285 290 295 300 305 310 315 320 325 330 335 340 345 350 355 360

Technical illustration: Oxford navigation chart with a magnified view of the Var. East scale.

Fig.8.39

Se poate observa că direcția vântului este din aproximativ  $030^\circ$  iar intensitatea sa de aproximativ 20 kt.

Totuși, avem nevoie să măsurăm valoarea vitezei puțin mai precis.

Vom roti marcajul vântului la ora 6, putând astfel să citim acum direcția mult mai precis. Putem citi acum lungimea segmentului vectorului vânt mult mai precis.

Astfel, direcția și viteza vântului sunt, în acest exemplu,  $034^\circ / 23$  kt. Acesta este vântul ce a afectat zborul aeronavei în ultimele 20 minute.

![Technical illustration: Navigation chart with two red circles highlighting true heading and depth scales.](../../../AR-NCN-ATO/f59439033d1f40109cf02bc02c1c289f_img.jpg)

The image shows a section of a nautical chart with two red circles highlighting specific areas. The top circle highlights the 'TRUE HEADING' scale, which is a circular dial with markings from 10 to 50. The bottom circle highlights a vertical scale on the left side of the chart, with markings from 100 to 140. A blue dot is at 140, and a red 'X' is at 110. The chart is labeled 'OXFORD' at the bottom.

TRUE HEADING

140

130

120

110

100

OXFORD

Technical illustration: Navigation chart with two red circles highlighting true heading and depth scales.

Fig.8.40
