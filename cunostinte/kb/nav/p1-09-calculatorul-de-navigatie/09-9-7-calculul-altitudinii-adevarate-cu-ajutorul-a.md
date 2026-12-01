🧭 Path: [KB](../../../INDEX.md) › [Navigație](../INDEX.md) › [9. Calculatorul de navigație](INDEX.md) › 9.7 Calculul altitudinii adevărate cu ajutorul altitudinii indicate și a temperaturii

> Sursă: `AR-NCN-ATO/AR-NCN-ATO.md` liniile 5024–5081 · 2 figuri

#### 9.7 Calculul altitudinii adevărate cu ajutorul altitudinii indicate și a temperaturii

Altitudinea este calibrată în raport cu atmosfera ISA, așadar cu un set de valori standard. Dacă temperaturile dintr-o anumită zi la diferite nivele ale atmosferei sunt diferite față de ISA, valoarea indicată pe altimetru nu va corespunde cu altitudinea reală. La nivele mari de zbor aceasta nu reprezintă o problemă așa de mare dar, la zborurile de la altitudini joase necesitatea cunoașterii altitudinii reale este importantă pentru a menține o separație față de sol.

$$\text{Altitudinea adevărată} = \text{Altitudinea indicată} + \left( \frac{\text{Deviația ISA}}{273} \times \text{Altitudinea indicată} \right)$$

sau

$$\text{Altitudinea reală} = \text{Altitudinea indicată} + \left( \text{Deviația ISA} \times \frac{4}{1000} \times \text{Altitudinea indicată} \right)$$

Exemplu: Altitudinea indicată este 20000 ft, SAT este  $-35^{\circ}\text{C}$ . Care este altitudinea adevărată?

ISA la FL200 este  $-25^{\circ}\text{C}$ , așadar SAT a noastră de  $-35^{\circ}\text{C}$  este ISA -  $10^{\circ}\text{C}$ . Înlocuind în ecuațiile de mai sus, obținem:

$$\text{Altitudinea reală} = 20000 + \left(-10 \times \frac{4}{1000} \times 20000\right)$$

$$\text{Altitudinea reală} = 20000 + (-800) = 19200 \text{ ft}$$

Utilizând același exemplu, vom calcula cu ajutorul calculatorului de navigație. În cadranul ALTITUDINE, aliniați 20000 ft cu SAT de  $-35^{\circ}\text{C}$ . Astfel, s-a stabilit relația dintre scara interioară cu cea exterioară

![A close-up of a circular airspeed indicator. The top scale is in knots (kts) with markings at 10, 11, 1:30, 1:40, 1:50, and 2:00. A red arrow points to 1:40. Below this is a scale for Mach number or pressure altitude with markings at 14.5, 20, -20, 0, 30, 20, 10, and 0. The word 'ALTITUDE' is written in blue. Other labels include 'Air Temp. °C', 'Air Alt. +1000ft', 'Air Temp. °C', and 'Air Alt. +1000ft'. A small 'TO CORRECT' label is visible in the bottom right corner.](../../../AR-NCN-ATO/f09700c4114f8ef516a3b509123d8934_img.jpg)

10 11  
1:30 1:40 1:50 2:00  
Mach N° or Press. Alt.  
Air Temp. °C -20 0  
30 20 10 0  
ALTITUDE  
Air Alt. +1000ft Air Temp. °C  
TO CORRECT  
MACH

A close-up of a circular airspeed indicator. The top scale is in knots (kts) with markings at 10, 11, 1:30, 1:40, 1:50, and 2:00. A red arrow points to 1:40. Below this is a scale for Mach number or pressure altitude with markings at 14.5, 20, -20, 0, 30, 20, 10, and 0. The word 'ALTITUDE' is written in blue. Other labels include 'Air Temp. °C', 'Air Alt. +1000ft', 'Air Temp. °C', and 'Air Alt. +1000ft'. A small 'TO CORRECT' label is visible in the bottom right corner.

Fig.8.33

Scara exterioară va indica acum valoarea altitudinii adevărate funcție de altitudinea indicată pe scara interioară, adică 19200 ft.

![Technical illustration: Pooleys CRP-5 computer flight computer dial with pointer indicators.](../../../AR-NCN-ATO/c33562796bebeda980b352f214e91fe3_img.jpg)

A technical illustration of a Pooleys CRP-5 computer flight computer. The dial features a central air speed indicator with a red arrow pointing to 19.2 and a black arrow pointing to 20. Other scales and indicators include altitude, air speed, and various numerical rings. The text 'POOLEYS CRP-5 COMPUTER' is visible on the left side of the dial.

19.2

20

AIR SPEED

ALTITUDE

CLIMB CORRE

POOLEYS CRP-5 COMPUTER

Technical illustration: Pooleys CRP-5 computer flight computer dial with pointer indicators.

Fig.8.34
