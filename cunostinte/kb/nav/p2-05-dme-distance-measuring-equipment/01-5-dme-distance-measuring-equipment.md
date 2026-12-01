🧭 Path: [KB](../../../INDEX.md) › [Navigație](../INDEX.md) › [5.DME (Distance Measuring Equipment)](INDEX.md) › 5.DME (Distance Measuring Equipment)

> Sursă: `AR-NCN-ATO/AR-NCN-ATO.md` liniile 8532–8659 · 3 figuri

### 5.DME (Distance Measuring Equipment)

Echipamentul de Măsurare a Distanței este un sistem radar secundar ce permite unei aeronave să stabilească distanța (mai degrabă distanța oblică decât cea orizontala) față de o stație de sol. Pilotul obține direcțiile magnetice precise de la radiofarul VOR și distanțele de la DME. Cele două stații sunt în mod normal alăturate.

![Photo: Two side-by-side photographs of a weather station and a solar-powered observatory structure.](../../../AR-NCN-ATO/adc08d42b6fa31c2305ad192d13171fd_img.jpg)

The left image shows a weather station with a red and white striped box, a tall red and white mast, and a smaller white mast in a grassy field under a blue sky. The right image shows a circular solar-powered observatory structure with a large solar panel array, a white box, and a fence in a green field under a blue sky.

Photo: Two side-by-side photographs of a weather station and a solar-powered observatory structure.

Fig.14.1

![Photo: Navigation system control panel with digital display and buttons.](../../../AR-NCN-ATO/b9487cf820a7b567410a3aaddf70e87b_img.jpg)

A black navigation system control panel with a digital display showing:

|      |     |     |             |
|------|-----|-----|-------------|
| 63.8 | 168 | 23  | 114.90      |
| NM   | KT  | MIN | FRQ RAD DST |

Below the display, the status indicators are:

|     |     |     |     |     |  |     |
|-----|-----|-----|-----|-----|--|-----|
| PAR | ENR | APR |     |     |  |     |
| VOR | RNV | HLD | ILS | USE |  | DSP |

The control panel includes the following buttons and controls:

- MODE:** VOR, R.NAV
- DME:** HOLD
- WAYPOINT:** USE, DSP
- FREQ-RAD-DST:** DATA
- A rotary knob for FREQ-RAD-DST.
- A pull ID knob.
- An OFF switch.

The panel is labeled "NAV SYSTEM" in the top right corner.

Photo: Navigation system control panel with digital display and buttons.

Fig.14.2

Frecvențele pe care operează un DME sunt între 926 și 1231 MHz în banda UHF cu o distanță de 1 MHZ între canale, totalizând 252 canale.

Între semnalul de interogare și cel de răspuns există o diferență de +/- 63 MHz. Canalele se măsoară de la 1 la 126X și de la 1 la 126Y.

Printre utilizările unui DME amintim:

1. furnizează o distanță oblică foarte precisă, o linie circulară de poziție iar împreună cu un alt DME sau VOR va furniza două linii de poziție.

2. convertește distanța oblică în GS și timp scurs atunci când aeronava este echipată cu un calculator de bord corespunzător
3. permite efectuarea unor zboruri mult mai precise în procedurile de așteptare și pe arcele DME
4. furnizează verificări ale distanței și înălțimii atunci când se execută
5. proceduri de apropiere nonprecizie
6. indică distanțe precise până la pragul pistei atunci când se execută o procedura ILS/DME.
7. facilitează identificarea radar atunci când pilotul raportează poziția sa față de VOR/DME
8. facilitează separația și controlul aeronavelor în spațiul non-radar față de o stație VOR/DME raportată de fiecare aeronavă în parte.
9. stă la baza unui sistem simplu de tip RNAV (Area Navigation) atunci când aeronava este echipată cu computerele necesare.
10. furnizează distanțe precise în sistemele RNAV mai precise și mai complexe

#### 5.1 Principiul de funcționare al DME

DME folosește principiul radarului secundar. Radarul primar detectează una din propriile transmisii care este reflectată de un obiect; radarul secundar detectează o transmisie-răspuns de la un transponder activat de un semnal de interogare/apelare.

DME operează cu ajutorul transmițătorului, în timpul zborului, care trimite o serie de impulsuri de apelare/interogare din aeronava și cu recepția impulsului provenit de la stația terestră DME. Transformă acest timp în *distanța în mile nautice* iar indicatorul DME, atunci când afișează această distanță cu indicația roșu OFF afară din raza vizuală, se spune ca s-a fixat.

*Notă:* Nu faceți confuzie între transponderul DME și stația terestră DME (și asociată cu echipamentul DME în timpul zborului) cu transponderul SSR din aeronavă (operat de către pilot și asociat cu radarul de supraveghere secundar de la sol).

![Technical illustration: VOR/DME coverage ranges and aircraft flight path geometry.](../../../AR-NCN-ATO/ace4f338edacd323905997912906e5db_img.jpg)

The diagram illustrates the coverage ranges of a VOR/DME station. An aircraft is shown flying at a flight level (FL 75) at a distance of 20 NM from the station. The station is located on a 500 ft GND surface. The VOR/DME station has a 5 NM coverage range to the left and a 1.2 NM (7,000 ft) coverage range directly ahead. A slant range of 20 NM is shown to the right. The plan range is 4.8 NM to the left and 19.9 NM to the right. The station is labeled VOR/DME, and the ground is labeled GND. The aircraft are labeled FL 75.

FL 75

5 NM

1.2 NM  
(7,000 ft)

20 NM  
Slant range

Plan range

4.8 NM

19.9 NM

500 ft GND

VOR/DME

GND

MSI

Technical illustration: VOR/DME coverage ranges and aircraft flight path geometry.

Fig. 14.4

Fiecare transponder DME de la sol poate face față la aprox. 100 de avioane în același timp, iar sistemul este făcut în așa fel încât să nu existe nicio posibilitate ca impulsuri de apelare/interogare de la un avion să determine o indicare incorectă a distanței la un alt avion.

De asemenea, deoarece frecvențele sunt special alese în așa fel încât stațiile cu frecvențe asemănătoare sunt situate departe una de alta din punct de vedere geografic, nu există șansele apariției interferențelor de la stația DME terestră greșită. Semnalele DME sunt transmisii în linie dreaptă (la fel ca și comunicațiile radio VHF, radar și VOR).

#### 5.2 Raza de acțiune și acoperirea unui DME

Transmisiile unui DME se supun regulii “liniei orizontului”. Astfel, cu cât sunt mai sus aeronava și radiofarul cu atât va fi mai mare și distanța teoretică de recepție. Relieful înalt va bloca raza de acoperire.

Efectul unghiului de inclinare va masca antena aeronavei de emițătorul de pe sol cauzând o întrerupere a fluxului semnalului. Cu toate acestea, circuitul de memorie asigură faptul că nu va fi nici o perturbație majoră în măsurarea distanței.

Pentru a preveni erori ale măsurării distanței ce pot fi cauzate de interferențe reciproce din două sau mai multe stații ce împart aceeași frecventă, acoperirea operațională alocată a fiecărei stații este publicată pentru fiecare DME în parte, aceasta fiind specificată în distanța și înălțime. Utilizarea unui DME dincolo de aceste limitări va rezulta în producerea de erori.

Pentru a elimina erorile ce apar din cauza reflexiei suprafeței Pământului, clădiri și teren muntos, receptorul aeronavei incorporează un Circuit de Protecție împotriva Ecoului.

#### 5.3 Acuratețea DME

Bazat pe o probabilitate de 95% acuratețea sistemului pentru un DME utilizat la navigație va trebui să dea o eroare de sistem ce nu trebuie să depășească +/-25 nm sau +/-1.25% din distanță. Sistemele de precizie nu trebuie să aibă erori mai mici de +/-0.2 nm.

Diferența dintre distanța oblică calculată și distanța pe sol reală crește cu cât aeronava este mai sus și mai aproape de stația DME. Ca regulă generală, diferența devine semnificativă atunci când aeronava se află la o distanță mai mică decât triplul înălțimii aeronavei. Atunci când aeronava se afla deasupra stației DME, aparatul din cabină va indica înălțimea aeronavei în mile nautice.

Viteza față de sol indicată de echipament, care este calculată din rata de schimbare a distanței oblice, devine mai imprecisă și va subindica viteza față de sol reală cu cât aeronava este mai aproape și mai sus față de stația DME.
