🧭 Path: [KB](../../../INDEX.md) › [Navigație](../INDEX.md) › [3. NDB/ADF](INDEX.md) › 3. NDB/ADF

> Sursă: `AR-NCN-ATO/AR-NCN-ATO.md` liniile 6550–6698 · 5 figuri

### 3. NDB/ADF

#### 3.1 Descriere generală

Radiofarul non-direcțional (NDB - non directional beacon) este cel mai simplu mijloc de radio-navigație folosit de aeronave. Este alcătuit dintr-un transmițător aflat la sol care transmite energie radio de frecvențe scurte și medii în toate direcțiile, de unde și numele - *radiofar non-directional*.

*Dispozitivul automat de găsire a direcției (ADF - automatic direction finder)* se află în avion și are un ac care indică direcția din care provin semnalele de la stația terestră selectată NDB. Această informație este foarte utilă pentru piloții care zboară în condiții instrumentale și / sau noaptea. Cu ceva timp în urmă, sistemul combinat ADF / NDB era cunoscut sub numele de *busola/compas radio*.

![Photo: A radio tower in a field and a digital heading display.](../../../AR-NCN-ATO/ba53f1f4ee4dcec3d37ce95684e7d5f7_img.jpg)

A two-part image showing a tall radio tower with a lattice base and a multi-lobed antenna array standing in a grassy field under a blue sky with scattered clouds. To the right is a close-up of a digital heading display (HDG) with a circular scale from 0 to 360 degrees. The needle points to approximately 330 degrees. The display is labeled 'HDG' in the bottom right corner.

Photo: A radio tower in a field and a digital heading display.

Fig.12.1

Un ADF setat corect indică direcția NDB selectat dinspre aeronavă. Zburând către un NDB este asemenea urmăririi indicațiilor acului busolei magnetice către Polul Nord - zburați către direcția indicată de ac și eventual veți ajunge să o survolați.

![Technical illustration: Cockpit view showing non-directional beacon signal and heading offset.](../../../AR-NCN-ATO/2f108a589e99e93fd7aa8fac626398c7_img.jpg)

A technical illustration of an aircraft cockpit. A dashed red line indicates the signal from a Non-directional beacon (NDB) transmitting on 295 kHz, which is 35° left of the aircraft's heading. The heading indicator shows a heading of 325. The airspeed indicator shows 118.10 knots, and the heading indicator shows 270. The heading indicator also shows 060 and 081. The heading indicator is labeled "ADF 295".

Non-directional beacon (NDB) transmitting on 295 kHz

35° left

325

118.10

270

060

081

ADF 295

Technical illustration: Cockpit view showing non-directional beacon signal and heading offset.

Fig.12.2

#### 3.2 Principiul de operare

**Radiofarul non-directional (NDB)** este partea aflată la sol din combinația amintită mai sus. Se numește *non-directional* deoarece nu există o direcție favorizată în transmisiile sale. NDB emite energie electromagnetică egală în toate direcțiile. Fiecare NDB transmite pe o frecvență dată în bandele de frecvență joasă sau medie (LF/ MF, între 190 - 1.750 kHz). NDB se prezintă sub forme diferite de antene: fie un stâlp, fie sub forma unui 'T' de dimensiuni mai mari, între doi stalpi.

Un semnal NDB ideal receptionat de către o aeronava poate fi precis cu o marjă de eroare de +/-2°; totuși, diferiți factori pot reduce precizia în mod semnificativ. Acești factori includ:

- Efectul furtunilor* care poate avea ca efect devierea acului ADF către o furtuna electrică din apropiere (nori cumulonimbus) și departe de NDB selectat.
- Efectul nopții* atunci când undele provenite de la un NDB se întorc la sol din ionosfera pot cauza aparitia interferentelor cu undele de suprafata de la NDB, rezultând foarte posibil într-un semnal slab și un ac ADF dezorientat (în special în zorii zilei sau la lăsarea serii).
- Interferențe* de la un alt NDB care transmite pe frecvențe similare.
- Efectul de munte* datorat reflecțiilor semnalelor de la NDB de munți.
- Efectul de coastă* cauzat de semnalul NDB care își schimba ușor direcția către zona de coastă când o intersectează la un anumit unghi.

Fiecare NDB este identificat printr-un semnal codificat Morse format din două sau trei litere care este transmis împreuna cu semnalul său normal. Acesta este cunoscut sub numele de *ident*.

Trebuie să identificați un NDB înainte de a-l folosi în scopuri de navigație în raza sa atribuită, iar dacă este folosit pe o perioadă mai lungă, reidentificat periodic.

Lipsa unui ident poate indica faptul că NDB nu funcționează, deși înca mai transmite (să zicem în scopuri de întreținere sau test) și nu trebuie folosit pentru navigație. Dacă este auzit un ident incorect, atunci acele semnale nu trebuie luate în considerare.

Pentru a identifica majoritatea NDB, selectati AUDIO de pe ADF, ascultați semnalul de tip cod Morse și confirmați corectitudinea sa.

Alte au alte caracteristici IDENT care sunt asociate cu tipul transmisiei. Anumite tipuri pot fi identificate cu selectorul modului ADF setat pe poziția ADF. În Europa continentală există NDB care necesită ca pilotul să selecteze BFO (beat frequency oscillator) pentru a permite identificarea. BFO 'atașează' un ton pe unda NDB pentru a o face audibilă.

Anumite NDB pot avea și transmisii de voce, cum ar fi ATIS (automatic terminal information service) la anumite aerodromuri. Este de asemenea posibil, într-o zonă în care comunicațiile radio au 'căzut' (VHF-COM), ca ATC să transmită mesaje voce adresate pilotului pe frecvența NDB. Pot fi recepționate pe ADF dacă se selectează AUDIO.

Partenerul din aer al NDB este **ADF**. Acesta funcționează pe principiul *compasului radio* în timp ce acul ADF indică direcția din care provine semnalul.

ADF are trei componente:

1. Receptorul ADF, pe care pilotul il setează pe frecvența NDB dorită și îl verifică cu ident.
2. Sistemul de antenă, compus dintr-o antenă rotativă (sau echivalentul său modern) și o antenă cadru, care împreună determină direcția din care provine semnalul.
3. Modul de prezentare al ADF în cabină, fie un cadran fix sau un cadran compas rotativ cu un indicator sau un ac care arată direcția din care provine semnalul. Instrumentul din cabină este instalat în panoul de instrumente, cu vârful cadranului reprezentând 'botul' avionului, iar baza, 'coada'. În mod ideal, acul ADF va fi orientat continuu și automat către stația terestră NDB.

![Flowchart: Antenna ADF location, display, and indicator needle.](../../../AR-NCN-ATO/3bcf441e475d32f500c28bc72cc35b1e_img.jpg)

The diagram illustrates the ADF system in three stages:

- Antena ADF montata sub fuselaj**: A photograph showing the ADF antenna mounted under the fuselage of an aircraft.
- Afisaj ADF**: A diagram of the ADF display unit, which includes a digital readout showing "480" and various control buttons.
- Roza ADF si acul indicator**: A diagram of the ADF indicator dial, showing a needle pointing towards the 6 o'clock position.

Antena ADF montata sub fuselaj

Afisaj ADF

Roza ADF si acul indicator

Flowchart: Antenna ADF location, display, and indicator needle.

Fig.12.3

Recepția îmbunătățită la un radio portabil este uneori posibilă prin rotirea sa într-o anumita poziție, datorită proprietăților direcției ale antenei receptoare. ADF funcționează pe același principiu.

Modurile de operare ale ADF sunt:

*OFF*: oprit

*ADF*: Poziția normală atunci când doriți afișarea automată de către ac a informațiilor referitoare la relevment. Majoritatea NDB pot fi identificate cu butonul selector în această poziție (și butonul de volum ajustat corespunzător).

*ANT* sau *REC*: Abrevieri de la antenă și receiver. În această poziție, este folosit doar semnalul de la antenă, fără nicio informație relevantă disponibilă la acul ADF. Motivul pentru această funcție este faptul că furnizează cea mai bună audibilitate pentru a facilita identificarea și o înțelegere mai bună a mesajelor voce. Nu lăsați niciodată această poziție dacă navigați folosind ADF - acul ADF va rămâne stabil fără nicio indicație clară a faptului că nu funcționează! Totusi, este posibil să identificați majoritatea NDB cu selectorul în poziția ADF (care este o poziție mai sigură) și să evitați poziția ANT.

*BFO* sau *CW*. Abrevieri pentru beat frequency oscillator sau carrier wave (unda purtatoare). Această poziție este selectată atunci când puținele unde NDB care folosesc transmisiile A0/A1 sau A1 și care sunt unde purtătoare nemodulare a căror transmisie este întreruptă având schema codului de identificare Morse a NDB. Din moment ce niciun mesaj voce nu poate fi transmis pe o undă nemodulată, BFO (ca parte integrantă a echipamentului aflat în aer) impune un ton pe semnalul undei purtătoare pentru a-l face audibil pilotului în așa fel încât să fie identificat semnalul NDB.

*TEST*: Selectarea acestei poziții va devia acul ADF de la poziția sa curentă. Trecerea selectorului din nou la poziția ADF ar trebui să determine acul să revină la indicarea direcției NDB. Aceasta funcție ar trebui testată de fiecare dată ca parte a procedurii de *selectare*, *identificare* și *acțiune a ADF*. Anumite aparate ADF au un buton separat de test care trebuie apăsat doar ca să devieze acul și apoi lasat pentru a verifica dacă revine la loc.

Butonul de volum va fi probabil separat de butonul de selectare a modurilor. Prin setarea volumului la căștile pilotului se înțelege că atât ident sau orice mesaj voce de pe semnaulul NDB vor fi auzite. Dacă recepția semnaulului este slabă în ADF, se va încerca ANT/REC iar dacă nu exista semnal de recepție, se va încerca BFO/CW.

![Photo: Front panel of a radio or cassette player with digital display and controls.](../../../AR-NCN-ATO/ffd08ed71f8fe40f48651642ad6aa48f_img.jpg)

A close-up photograph of a dark-colored electronic device, likely a car radio or cassette player. The front panel features a digital display showing the numbers '2 2 1'. To the left of the display are several controls: a rotary knob labeled 'EXR' with 'ADF' and 'REC' above it, a switch labeled 'BFO' with 'OFF' to its right, and a 'VOL' knob at the bottom left. The word 'ADF' is printed vertically to the left of the display.

ADF EXR  
REC  
BFO OFF  
VOL

ADF 2 2 1

Photo: Front panel of a radio or cassette player with digital display and controls.

Fig.12.4

NDB transmite pe o frecvență cuprinsă între 190 - 1.750 kHz, cea mai obisnuită bandă fiind 250 - 450 kHz. Pentru a permite facilitarea alegerii unei anumite frecvențe, ADF moderne au butoane care permit o alegere digitală în intervale de 100, 10 și 1 kHz. Anumite ADF pot avea un selector de bandă (200 - 400; 400 - 1.600 kHz), având fie un buton de căutare fie unul digital de reglaj fin.

#### 3.3 Modalitățile de prezentare ale ADF în cabină

Scopul principal al ADF în avion este ca acul sau să indice direct către stația terestră NDB.

ADF se prezintă sub forma unui cadran așezat vertical în panoul de instrumente, în așa fel încât:

- dacă acul indică în sus, NDB se află în față
- dacă acul indică în jos, atunci NDB este în spate
- dacă acul indică în lateral, inseamna ca NDB se află undeva în partea laterală a axei avionului

Pentru a informa pilotul în acest sens, se folosesc diferite modalități de prezentare, din care vom enumera trei:

- Roza fixa ADF sau indicatorul gismentului (RBI = relative bearing indicator)
- Roza rotativa ADF
- Indicatorul radio magnetic (RMI = radio magnetic indicator)

![Two side-by-side views of a digital compass. The left view shows a 3D perspective with a yellow arrow pointing to 15 and a red crosshair at 18. The right view shows a 2D top-down view with a yellow arrow pointing to 6 and a red crosshair at 12. Both views have a scale from 0 to 33 and a 'HDG' logo in the bottom left corner.](../../../AR-NCN-ATO/b01ec626d8a0cbbebb8b2b51290bdbbd_img.jpg)

The image displays two views of a digital compass. The left view is a 3D perspective showing a yellow arrow pointing to 15 and a red crosshair at 18. The right view is a 2D top-down view showing a yellow arrow pointing to 6 and a red crosshair at 12. Both views have a scale from 0 to 33 and a 'HDG' logo in the bottom left corner.

Two side-by-side views of a digital compass. The left view shows a 3D perspective with a yellow arrow pointing to 15 and a red crosshair at 18. The right view shows a 2D top-down view with a yellow arrow pointing to 6 and a red crosshair at 12. Both views have a scale from 0 to 33 and a 'HDG' logo in the bottom left corner.

Fig.12.5 RBI și RMI
