🧭 Path: [KB](../../../INDEX.md) › [Navigație](../INDEX.md) › [2. Dispozitivul de localizare a direcției VHF (VDF)](INDEX.md) › 2.2 Informații disponibile de la ADF

> Sursă: `AR-NCN-ATO/AR-NCN-ATO.md` liniile 6071–6173 · 3 figuri

#### 2.2 Informații disponibile de la ADF

Relevmentele pe care le poate cere un pilot de la un operator VDF sunt:

- QDM - relevment magnetic către stație
- QDR - relevment magnetic de la stație (reciproca lui QDM)
- QTE - relevment adevărat de la stație;

![Technical illustration: Navigation diagrams showing magnetic north, true north, and bearings for VDF.](../../../AR-NCN-ATO/6399940001d500190d1024ea66f2f7f0_img.jpg)

The diagram illustrates three scenarios for determining bearings to a VDF (Vice President's Defense Facility) from an airplane.

- Left:** Magnetic North (MN) is 080° from the airplane. The bearing to VDF is QDM 080° (reciprocal of QDR).
- Middle:** Magnetic North (MN) is 260° from the airplane. The bearing to VDF is QDR 260°.
- Right:** Magnetic North (MN) is 254° from the airplane. True North (TN) is 6°W of MN. The bearing to VDF is QTE 254°.

Labels include: MN, VDF, QDM, QDR, QTE, TN, and Variation 6°W.

Technical illustration: Navigation diagrams showing magnetic north, true north, and bearings for VDF.

Fig.11.3

**QDR** - relevmentul magnetic de la stație, este util pentru orientare. QDR reprezintă informație similară unui radial VOR. QTE, relevmentul adevarat față de stație, este util dacă doriți să trasați o linie de poziție de la stația terestră VDF la avion, pe hartă (raportată la nordul adevarat). Totusi, QDM este relevmentul VDF folosit cel mai adesea.

**QDM** - Folosit cel mai frecvent, este capul pe care trebuie să-l ia avionul pentru a se îndrepta direct către stația ADF, în condiții de vânt zero. Totuși, având vânt lateral,

trebuie aplicat un unghi de corecție a vântului (WCA - Wind Correction Angle) pentru a contracara deriva, dacă trebuie obținut un drum aproximativ drept, în loc de unul curbat, gen 'curba câinelui'.

La vitezele tipice ale avioanelor ușoare, este normal ca un pilot să solicite QDM la fiecare jumatate de minut aproximativ și să modifice HDG dacă este necesar.

![Technical illustration: Aircraft navigation and wind conditions along a flight path.](../../../AR-NCN-ATO/6541fef32fd472072600f905d8b11009_img.jpg)

The diagram illustrates a flight path with three aircraft. The first aircraft is at the left, with a magnetic north (MN) arrow pointing upwards. A red line represents the flight path, labeled 'QDM'. The second aircraft is in the middle, and the third is at the right. Wind conditions are indicated: 'Direct headwind' at the top and 'Direct tailwind or nil wind' at the bottom. Each aircraft has a 'MH 080' label. The third aircraft is connected to a 'VDF' (VHF Digital Radio) station. Angles of 080° are marked between the magnetic north and the flight path, and between the flight path and the third aircraft.

MN

Direct headwind

VDF

080°

MH 080

QDM

080

MH 080

MH 080

Direct tailwind or nil wind

Technical illustration: Aircraft navigation and wind conditions along a flight path.

Fig.11.4

Dacă QDM este luat drept cap în condiții de vânt lateral, atunci avionul va devia în direcția în care suflă vântul și QDM se va schimba treptat. Urmatorul QDM furnizat de către operatorul de la sol va fi diferit față de primul.

În Fig. 11.5., un QDM inițial de 080 a devenit QDM 075, așadar pilotul ar vira ușor stânga de la un HDG 080°M la un HDG 075°M (noul QDM) pentru a continua drumul curbat către stație.

Pe măsură ce avionul își continuă drumul, vor urma și alte schimbări ale QDM cerute de operator, rezultatul final fiind un traseu curbat cu avionul ajuns deasupra stației terestre, aproximativ în vânt - nu tocmai o sosire 'ca la carte'!

![Technical illustration: Aircraft communication and navigation paths to a VDF station.](../../../AR-NCN-ATO/5199d255473623b85726fdb4f67dec8b_img.jpg)

The diagram illustrates a sequence of three aircraft flying towards a VDF (Very High Frequency Directional) station. The aircraft are labeled with their identifiers: MH 080, MH 080, and MH 070. The VDF station is labeled 'VDF'.

Communication paths are shown as blue arrows:

- A blue arrow labeled 'QDM 080' points from the first aircraft (MH 080) to the VDF.
- A blue arrow labeled 'QDM 075' points from the second aircraft (MH 080) to the VDF.
- A blue arrow labeled 'QDM 070' points from the third aircraft (MH 070) to the VDF.

A red curved arrow indicates the aircraft's flight path as they turn towards the VDF. Text at the bottom reads 'Turns into MH 075, etc'.

The aircraft are shown in a line, with the third aircraft turning towards the VDF. The VDF is represented by a circle with a dot in the center.

Technical illustration: Aircraft communication and navigation paths to a VDF station.

Fig.11.5

O sosire mai eficientă poate fi realizată luând în considerare efectul vântului, mai exact, folosind un WCA în vânt pentru a contracara deriva.

#### 2.3 Acuratețea relevmentului VDF

Calitatea relevmentelor obținute prin VDF este clasificată de către operatorul VDF de la sol pentru pilot ca fiind:

*Clasa A* - cu o precizie de +/- 2°

*Clasa B* - cu o precizie de +/- 5°

*Clasa C* - cu o precizie +/- 10°

*Clasa D* - mai puțin precise decât Clasa C

Cele mai moderne echipamente au o precizie de +/- 1°, deși precizia poate fi afectată de:

- erori VDF de locație cum ar fi reflectările de la denivelările solului, clădirilor, aeronavelor sau vehiculelor
- erori VDF de propagare determinate de propagarea neregulată deasupra terenurilor diferite, mai ales dacă avionul se află la distanță mare față de stația terestră VDF.

#### 2.4 Zborul pe rută prin VDF
