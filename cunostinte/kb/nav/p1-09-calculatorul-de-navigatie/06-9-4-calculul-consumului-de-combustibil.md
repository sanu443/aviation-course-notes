🧭 Path: [KB](../../../INDEX.md) › [Navigație](../INDEX.md) › [9. Calculatorul de navigație](INDEX.md) › 9.4 Calculul consumului de combustibil

> Sursă: `AR-NCN-ATO/AR-NCN-ATO.md` liniile 4731–4783 · 2 figuri

#### 9.4 Calculul consumului de combustibil

Problema consumului de combustibil funcționează pe același principiu ca problemele de distanță/viteză/timp. În mod normal obținem un consum orar, deci vom folosi baza 60, și vom citi răspunsul în minute. Dacă se obțin mai mult de 60 minute, vom utiliza scara galbenă pentru conversia minutelor în ore și minute.

Exemplul 1: Consumul dumneavoastră orar este de 2300kg/h. Până la destinație este 1 ora și 37 minute de zbor. Cât combustibil veți folosi?

![Photo: Pooley's CRP-5 Computer flight computer dial with a red pointer.](../../../AR-NCN-ATO/62b6e7a880c6f66e10e758c287f5c1a8_img.jpg)

A photograph of a circular Pooley's CRP-5 Computer flight computer. The dial is white with black and red markings. It features a central needle pointing towards the 'AIR SPEED' scale. The dial is divided into several concentric rings with labels for 'POOLEY'S CRP-5 COMPUTER', 'km-m-ltr', 'yards', 'Spg. ft.', 'imp gal', 'log s/n', 'ft/eq', 'COMP CORR.', 'DENSITY', 'ALTITUDE', 'AIR SPEED', and 'MOLUS'. A red arrow points from the center towards the 'AIR SPEED' scale.

POOLEY'S CRP-5 COMPUTER

km-m-ltr 10 20 30 40 50 60 70 80 90 100

yards 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 43 44 45 46 47 48 49 50 51 52 53 54 55 56 57 58 59 60 61 62 63 64 65 66 67 68 69 70 71 72 73 74 75 76 77 78 79 80 81 82 83 84 85 86 87 88 89 90 91 92 93 94 95 96 97 98 99 100

Spg. ft. 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 43 44 45 46 47 48 49 50 51 52 53 54 55 56 57 58 59 60 61 62 63 64 65 66 67 68 69 70 71 72 73 74 75 76 77 78 79 80 81 82 83 84 85 86 87 88 89 90 91 92 93 94 95 96 97 98 99 100

Photo: Pooley's CRP-5 Computer flight computer dial with a red pointer.

Fig.8.23

Țineți minte că minutele sunt întotdeauna pe scara interioară.

Setați tringhiul negru în dreptul valorii 2300. Aliniați cursorul cu 1 oră 37 minute pe scara galbenă sau 97 minute pe scara interioară. Citiți valoarea răspunsului: 37.2 pe scara exterioară. Ordinul de mărime evident al răspunsului este 3720 kg.

Utilizând un computer digital veți obține valoarea 3718.33 kg.

Exemplul 2: Ați utilizat 3700 litri în 1 oră și 45 minute. Care este consumul dumneavoastră orar?

Se caută valoarea 3700 pe scara exterioară pe care se pune cursorul. Aduceți 1 oră și 45 minute (105 minute) de pe scara minutelor în aliniament cu cursoul. Utilizați scara galbenă pentru a converti orele și minutele în minutele necesare.

Citiți valoarea consumului din dreptul tringhiului negru. Răspunsul este 21.1, dar respectând ordinul de mărime, valoarea consumului va fi 2110 kg/h.

![Technical illustration: Poolvys CRP-5 computer flight computer dial with scales and indicators.](../../../AR-NCN-ATO/b4c825454b7a89b4d7744e4f45521174_img.jpg)

The image shows a circular flight computer dial for the Poolvys CRP-5 computer. The dial is divided into several concentric rings and sections:

- Outer Ring:** Contains a scale for time in hours and minutes (0 to 60).
- Inner Ring:** Contains a scale for speed in knots (0 to 180) and a scale for altitude in feet (0 to 10,000).
- Center:** Features a scale for air speed and a scale for air temperature. A pointer indicates the current air speed and temperature.
- Altitude and Density Scales:** A scale for altitude (0 to 10,000 feet) and a scale for density (0 to 1.000 g/cm³).
- COMP CORR:** A scale for compass correction.
- Speed Scales:** A scale for speed in knots (0 to 180) and a scale for speed in miles per hour (0 to 120).
- Yards and Nautical Miles:** Scales for distance in yards and nautical miles.
- Inches and Feet:** Scales for distance in inches and feet.

The dial is labeled "POOLVYS CRP-5 COMPUTER" on the left side. A red arrow points to a specific position on the speed scale.

Technical illustration: Poolvys CRP-5 computer flight computer dial with scales and indicators.

Fig.8.24
