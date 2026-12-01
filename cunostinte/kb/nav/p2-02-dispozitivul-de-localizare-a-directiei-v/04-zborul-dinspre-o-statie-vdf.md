🧭 Path: [KB](../../../INDEX.md) › [Navigație](../INDEX.md) › [2. Dispozitivul de localizare a direcției VHF (VDF)](INDEX.md) › Zborul dinspre o stație VDF

> Sursă: `AR-NCN-ATO/AR-NCN-ATO.md` liniile 6321–6549 · 7 figuri

##### Zborul dinspre o stație VDF

Atunci când vă aflați pe drum dinspre o stație terestră VDF, valoarea QDM este reciproca drumului dinspre stație. De exemplu, pentru a menține un drum de  $060^{\circ}\text{M}$  dinspre stația terestră VDF, avionul trebuie să zboare în așa fel încât valoarea QDM 240 să fie menținută.

![Technical illustration: Satellite tracking geometry showing VDF, QDM, and desired track with satellites.](../../../AR-NCN-ATO/9b069184e680aac7a22df55de63370fa_img.jpg)

The diagram illustrates a satellite tracking scenario. A vertical line labeled 'W/V' points downwards. A point labeled 'VDF' is on a red line representing the 'Desired track'. A satellite is shown on this track, with a line labeled 'QDM 240' pointing from VDF to the satellite. Another satellite is further along the track, with a line labeled 'Desired track 060' pointing from the first satellite to the second. The satellites are depicted as gray planes with a white circle on top containing the letters 'D1' and 'D2'.

W/V

VDF

QDM  
240

Desired track  
060

D1

D2

Technical illustration: Satellite tracking geometry showing VDF, QDM, and desired track with satellites.

Fig.11.14

Dacă QDM declarat se deplasează în dreapta valorii QDM, avionul a deviat la stânga față de drumul dorit și ar trebui virat la dreapta pentru a-l reintercepta. Acesta este același răspuns ca și în cazul vârfului acului RMI care se deplasează în dreapta valorii QDM.

![Technical illustration: Aircraft navigation diagram showing desired track and QDM turn instruction.](../../../AR-NCN-ATO/88842d98d695fe6a281f8af82f9ac951_img.jpg)

W/V

Stated QDM  
moving right,  
**turn right**

VDF

DI

MH  
050

Desired track  
060

The diagram illustrates a navigation scenario. A VDF (Vessel Directional Facility) is at the bottom left, and a desired track line labeled '060' extends from it. Two aircraft, each labeled 'DI' and 'MH 050', are shown on the track. The first aircraft is positioned above the track line, and the second is below it. A north arrow labeled 'W/V' is on the left. Text in the center indicates a 'Stated QDM moving right, turn right' instruction.

Technical illustration: Aircraft navigation diagram showing desired track and QDM turn instruction.

Fig.11.15

În acest caz, pilotul ar trebui să vireze la dreapta și să crească HDG (să zicem MH 060), ceea ce va permite vântului să 'împinga' avionul din nou pe drumul dorit și să ceară QDM până când se obține QDM 240. La acest moment, pentru a menține QDM 240, se va lua un cap magnetic în consecință, să zicem MH 055.

Dacă QDM declarat se deplasează în stânga valorii QDM, avionul a deviat la dreapta față de drumul dorit și ar trebui virat la stânga pentru a-l reintercepta. Acesta este același răspuns ca și în cazul vârfului acului RMI care se deplasează în stânga valorii QDM.

![Technical illustration: Aircraft navigation and turn guidance diagram along a desired track.](../../../AR-NCN-ATO/73c1c618c62f3c02bf5e24165816ba96_img.jpg)

The diagram illustrates an aircraft's navigation and turn guidance. A red line represents the "Desired track" with a heading of 060. A north arrow labeled "W/V" points upwards. Two aircraft are shown on the track, both labeled "DI" and "MH 050". The first aircraft is turning left, indicated by a curved arrow. The second aircraft is shown with a "Stated QDM moving left, **turn left**" instruction. A "VDF" (VHF Directional Facility) is marked at the bottom left.

W/V

Desired track  
060

MH  
050

DI

Stated QDM  
moving left,  
**turn left**

MH  
050

DI

VDF

Technical illustration: Aircraft navigation and turn guidance diagram along a desired track.

Fig.11.16

În acest caz, din moment ce avem MH 050, care permite o estimare a derivei de 10°, a adus avionul în partea dreaptă a drumului, pilotul ar trebui să vireze la stânga și să reduca capul (să zicem MH 040) și să ceară QDM până când se obține QDM 240. La acest moment, pentru a menține QDM 240, se va lua un cap magnetic în consecință, să zicem MH 045 luând în considerare un WCA de 15° în vânt.

În condiții de vânt cunoscute, folosiți metoda aprecierii celui mai bun WCA, ca punct inițial în încercarea de a menține valoarea QDM, modificând capul magnetic în cazul în care QDM real se schimbă de la valoarea inițială.

În condiții de vânt necunoscute, când nu putem estima un WCA corespunzător pentru a contracara deriva, o procedură simplă este să luăm QDM drept cap magnetic și să observăm ce se întâmplă. Corecțiile corespunzătoare pot fi făcute ulterior pe măsură ce schimbările indicațiilor QDM devin evidente.

**Atunci când zburați pe rută dinspre stația VDF:**

- virați la dreapta dacă QDM respectiv se deplasează în dreapta valorii;
- virați la stânga dacă QDM respectiv se deplasează în stânga valorii.

Observați că indicațiile de mai sus sunt identice cu cele de la zborul pe rută către o stație terestră VDF.

![Technical illustration: Aircraft flight path and desired track with stated QDM.](../../../AR-NCN-ATO/612f485c508ab6745d6dfe894f15e8cc_img.jpg)

The diagram illustrates a sequence of aircraft (DI) flying along a desired track (060) and a stated QDM path. The aircraft are labeled with their QDM values: 045, 045, 040, 040, 050, 050, and 050. The path starts at the VDF (Datum) with QDM 240. A note indicates that the aircraft is moving left and turning left.

Desired track 060

Stated QDM  
moving left,  
**turn left**

Datum  
QDM 240  
VDF

MH 045  
DI

MH 045  
DI

MH 040  
DI

MH 040  
DI

MH 050  
DI

MH 050  
DI

Technical illustration: Aircraft flight path and desired track with stated QDM.

Fig.11.17

**Reguli ale zborului pe rută cu ADF**

Determinați valoarea QDM pentru drumul dorit;

- spre: valoarea QDM = drumul dorit
- dinspre: valoarea QDM = reciproca drumului dorit (180 - QDM)

Folosiți metoda aprecierii celui mai potrivit WCA pentru a stabili un cap magnetic inițial în încercarea de a menține valoarea QDM.

Atât drumul spre cât și dinspre o stație terestră VDF:

- dacă QDM declarat se deplasează în stânga valorii, virați la stânga;
- dacă QDM declarat se deplasează la dreapta, virați dreapta (tratati QDM declarat pe DI ca un instrument de comandă).

Survolarea unei stații terestre VDF

Pe măsură ce avionul survolează (sau se apropie de survolarea stației) stația terestră VDF, operatorul de la sol va fi în incapacitatea de a determina direcția din care sunt recepționate semnalele VHF-COM, deși comunicatiile voce vor fi recepționate normal. Va raporta acest pilot ca “relevment zero”.

Dacă drumul dinspre stație diferă semnificativ față de drumul spre aceasta, pilotul va trebui să ia un cap de interceptare corespunzător până când valoarea QDM pentru drumul dinspre stație este stabilit, moment în care ar trebui menținut un drum normal pe rută.

![Technical illustration: Airspace navigation diagram showing aircraft tracks, QDMs, and VDF with no bearing.](../../../AR-NCN-ATO/03a73cf37615028406f13c2aea732d60_img.jpg)

The diagram illustrates a navigation scenario involving multiple aircraft and a VDF (Vessel Detection Facility). The aircraft are labeled with their QDM (Quadrant Distance Mark) numbers: QDM 180, QDM 205, QDM 225, QDM 235, and QDM 310. The aircraft are shown on two distinct tracks: 'Desired track 055 (datum QDM 235)' and 'Desired track 310 (datum QDM 310)'. A VDF is marked with a green circle and the text 'No bearing'. A north arrow (MN) is also present.

VDF

No bearing

Desired track 055 (datum QDM 235)

Desired track 310 (datum QDM 310)

QDM 180

QDM 205

QDM 225

QDM 235

QDM 310

MN

Technical illustration: Airspace navigation diagram showing aircraft tracks, QDMs, and VDF with no bearing.

Fig.11.18

Cererile de QDM de către pilot ar trebui să fie mai frecvente cu cât avionul se află mai aproape de stația terestră în așa fel încât ajustari ale capului magnetic să fie posibile.

##### **Alte utilizari ale VDF**

Relevmentele obținute prin VDF pot fi folosite pentru anumite scopuri navigaționale. De exemplu, puteți cere un QDM când survolați o stație VDF pentru a verifica dacă o survolați într-adevăr.

![Technical illustration: Airplane tracking from VDF with a 270-degree arc and callout.](../../../AR-NCN-ATO/48fecf94dd9fb955caddbf2fb01b7b9b_img.jpg)

The diagram shows an airplane labeled 'DI' with a tail code 'MH 330'. A line connects the VDF (Vessel Data Facility) to the airplane. A circular arc around the airplane is labeled '270°'. A callout box points to the VDF with the text: "Golf Alpha Echo" QDM 240.

MH 330  
DI  
270°  
"Golf Alpha Echo"  
QDM 240  
VDF

Technical illustration: Airplane tracking from VDF with a 270-degree arc and callout.

Fig.11.19

O linie de poziție dată de un relevment VDF poate fi folosita împreună cu altă linie de poziție de la un VOR, NDB sau chiar o altă stație VDF pentru a fixa poziția avionului.

![Technical illustration: Air traffic control radar display showing aircraft position, bearings, and distances.](../../../AR-NCN-ATO/c817f3df24c6107d07c517dce71ed086_img.jpg)

The diagram illustrates an air traffic control (ATC) scenario. A radar screen shows an aircraft labeled "RBI (ADF)" with a heading of 000 and a distance of 230 to the left. A callout box indicates "Golf Alfa Echo" QDM 230. A VDF station is at the bottom left, and an NDB station is at the bottom right. Distances and bearings are marked: 050 from VDF to the aircraft, 140 from the aircraft to NDB, and 320 from NDB to VDF.

DI  
RBI (ADF)  
020  
000  
230  
140  
050  
091  
120  
"Golf Alfa Echo"  
QDM 230  
VDF  
NDB

Technical illustration: Air traffic control radar display showing aircraft position, bearings, and distances.

Fig.11.20
