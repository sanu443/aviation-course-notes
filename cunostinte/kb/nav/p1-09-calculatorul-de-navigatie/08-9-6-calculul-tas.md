🧭 Path: [KB](../../../INDEX.md) › [Navigație](../INDEX.md) › [9. Calculatorul de navigație](INDEX.md) › 9.6 Calculul TAS

> Sursă: `AR-NCN-ATO/AR-NCN-ATO.md` liniile 4865–5023 · 5 figuri

#### 9.6 Calculul TAS

Pentru a corecta CAS în TAS este necesară împărțirea rădăcinii pătrare a densității relative.

$$CAS = TAS \sqrt{densitatea\ relativă}$$

| Flight Level | ISA Temp<br>(°C) | Pressure<br>(hectopascals) | ISA Density<br>(gm/m3) | Number of feet to a<br>hectopascal at this<br>level |
|--------------|------------------|----------------------------|------------------------|-----------------------------------------------------|
| 00           | 15               | 1013.25                    | 1225                   | 27                                                  |
| 50           | 5                | 843                        | 1056                   | 32                                                  |
| 100          | -5               | 697                        | 905                    | 37                                                  |
| 150          | -15              | 572                        | 771                    | 43                                                  |
| 200          | -25              | 466                        | 653                    | 51                                                  |
| 250          | -35              | 376                        | 549                    | 61                                                  |

Densitatea relativă se referă la valoarea acesteia în condiții ISA la MSL, adica 1.225 kg/m<sup>3</sup>.

Să presupunem că zburăm la 100 kt CAS la FL200 în condiții ISA. Densitatea la acest nivel este 653 g/m<sup>3</sup>. Pentru a calcula densitatea relativă:

$$densitatea\ relativă = \frac{653}{1225} = 0.5331$$

Astfel:

$$\sqrt{densitatea\ relativă} = \sqrt{53.5331} = 0.7301$$

$$\text{Deci, cu CAS} = 100\text{ kt}, TAS = \frac{100}{0.7301} = 136\text{ kt}$$

Pe calculatorul de navigație avem 4 cadrane marcate VITEZĂ, COMP CORR (corecție de compresibilitate), ALTITUDINE și ALTITUDINE DENSIMETRICĂ.

![Technical illustration: Annotated diagram of a flight computer showing altitude, air speed, and density altitude.](../../../AR-NCN-ATO/dcd49ce2814873afd15074efc28a661f_img.jpg)

The diagram illustrates a flight computer with red arrows pointing to key parameters:

- ALTITUDE**: Indicated by a red arrow pointing to the outermost scale.
- COMP CORR**: Indicated by a red arrow pointing to the 'COMP CORR' section on the left.
- AIR SPEED**: Indicated by a red arrow pointing to the 'AIR SPEED' scale.
- DENSITY ALTITUDE**: Indicated by a red arrow pointing to the 'DENSITY ALTITUDE' scale.

The flight computer is labeled 'POOLEYS CRP - COMPUTER' and includes scales for 'Altitude', 'Air Speed', 'Density Altitude', and 'Comp Corr'.

Technical illustration: Annotated diagram of a flight computer showing altitude, air speed, and density altitude.

Fig.8.28

În cadranul VITEZĂ, aliniați FL200 cu  $-25^{\circ}\text{C}$ . Această acțiune a afectat poziția scării interioare față de cea exterioară, acestea fiind aliniate funcție de raportul rădăcinii pătrate a densității relative. Dacă se dorește verificarea acestui lucru, priviți către valoarea 1 (scrisă ca 10) pe scara exterioară. În dreptul ei, pe scara interioară, se va vedea valoarea raportului, adică 0.7301.

![Technical illustration: Airspeed indicator and airspeed calculation slide on an aircraft airspeed indicator.](../../../AR-NCN-ATO/85dba467885c4b4372fb12c02e2a9641_img.jpg)

This diagram shows a close-up of an aircraft's airspeed indicator and the airspeed calculation slide. The slide is a light blue rectangular area with a scale for airspeed. The scale is labeled 'AIR SPEED' and ranges from -80 °C to 0 °C. The 'TO COMPUTE T.A.S. FROM MACH NO. OR R.A.S.' section is also visible. The slide is positioned over the main airspeed indicator, which has a yellow 'HOURS' scale and a blue 'imp. gal.' scale. The 'U.S. gal.' scale is also visible at the bottom. The 'Air Temp. °C' and 'Air Press. Alt x 10' are labeled on the left side of the slide.

The airspeed calculation slide is a light blue rectangular area with a scale for airspeed. The scale is labeled 'AIR SPEED' and ranges from -80 °C to 0 °C. The 'TO COMPUTE T.A.S. FROM MACH NO. OR R.A.S.' section is also visible. The slide is positioned over the main airspeed indicator, which has a yellow 'HOURS' scale and a blue 'imp. gal.' scale. The 'U.S. gal.' scale is also visible at the bottom. The 'Air Temp. °C' and 'Air Press. Alt x 10' are labeled on the left side of the slide.

Technical illustration: Airspeed indicator and airspeed calculation slide on an aircraft airspeed indicator.

Fig.8.29

Acum, avem CAS pe scara interioară și TAS pe cea exterioară. Conform explicației de mai sus, 100 kt CAS la FL200 și -25°C echivalează cu 136 kt TAS.

![A close-up of a flight instrument, likely a airspeed indicator, showing a yellow arc with markings from 1.20 to 2.00. A red arrow points to the 1.40 mark. Other labels include 'Air Temp. °C', 'Alt. x1000ft.', 'ALTITUDE', 'Mach No. or Press. Alt x', 'Air Temp.', 'Air Temp.', 'Sp.G. 70', 'lbs 18', and 'HOU'.](../../../AR-NCN-ATO/f8b9cd80c1c2f90dcc644b4c3cc30aaa_img.jpg)

1-m-ltr.  
10  
yards  
11  
12  
8  
9  
13  
1.20  
1.30  
10  
14  
1.40  
15  
Sp.G. 70  
16  
75  
80  
17  
lbs 18  
12  
13  
1.50  
2.00  
HOU  
Air Temp. °C  
+40  
30  
20  
10  
0  
ALTITUDE  
Mach No. or Press. Alt x  
Air Temp.  
Air Temp.  
TO  
Mach

A close-up of a flight instrument, likely a airspeed indicator, showing a yellow arc with markings from 1.20 to 2.00. A red arrow points to the 1.40 mark. Other labels include 'Air Temp. °C', 'Alt. x1000ft.', 'ALTITUDE', 'Mach No. or Press. Alt x', 'Air Temp.', 'Air Temp.', 'Sp.G. 70', 'lbs 18', and 'HOU'.

Fig.8.30

O alta metodă, folosind doar calculatorul de navigație este prezentată sub forma următorului exemplu:

Sunteți la 18000 ft iar SAT este -30°C. CAS este 170 kt. Cât este valoarea TAS?

În cadranul VITEZĂ, setați altitudinea (18000 ft) raportată la COAT (-30°C).

![A close-up of an air speed indicator dial. The dial has two scales: the top one is in degrees Celsius (°C) with markings from -80 to 3.00, and the bottom one is in feet per second (ft/s) with markings from -80 to +50. A red needle points to approximately 40 °C and 20 ft/s. The words 'AIR SPEED' are written in blue, and a red instruction at the bottom reads 'TO COMPUTE T.A.S. FROM MACH N° OR R.A.S.'](../../../AR-NCN-ATO/663d0e0cf003dae19574fe98e5c00e73_img.jpg)

3.00

-56.5

40

-80 °C

0

+50

20

15

0ft

0

-40

-56.5

-80 °C

+50

**AIR SPEED**

TO COMPUTE T.A.S. FROM  
MACH N° OR R.A.S.

A close-up of an air speed indicator dial. The dial has two scales: the top one is in degrees Celsius (°C) with markings from -80 to 3.00, and the bottom one is in feet per second (ft/s) with markings from -80 to +50. A red needle points to approximately 40 °C and 20 ft/s. The words 'AIR SPEED' are written in blue, and a red instruction at the bottom reads 'TO COMPUTE T.A.S. FROM MACH N° OR R.A.S.'

Fig.8.31

Căutați valoarea 170 kt CAS pe scara interioară. Mutați cursorul dacă este nevoie. Citiți acum valoarea indicată de scara exterioară (220 kt TAS)

![Technical illustration: Pookey's CRP-5 computer flight computer dial with pointer and annotations.](../../../AR-NCN-ATO/99a0eddf16e836f411661acee6facd17_img.jpg)

A technical illustration of a circular flight computer dial, labeled 'POOKEY'S CRP-5 COMPUTER'. The dial features concentric rings for time (hours, minutes), air temperature, altitude, and other parameters. A red arrow points to the 'Air Temp' scale, with the number '22' written above it. The dial includes labels for 'AIR TEMP', 'AIR PRESS', 'ALTITUDE', 'DEPTH', and 'ECONOMY'.

The dial is marked with 'POOKEY'S CRP-5 COMPUTER' on the left side. The outer ring is marked with hours (12, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11) and minutes (0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100). The inner rings include 'AIR TEMP', 'AIR PRESS', 'ALTITUDE', 'DEPTH', and 'ECONOMY'. A red arrow points to the 'Air Temp' scale, with the number '22' written above it. The dial also includes labels for 'km-m-ltr', 'km', 'm', 'ft', and 'in'.

Technical illustration: Pookey's CRP-5 computer flight computer dial with pointer and annotations.

Fig.8.32
