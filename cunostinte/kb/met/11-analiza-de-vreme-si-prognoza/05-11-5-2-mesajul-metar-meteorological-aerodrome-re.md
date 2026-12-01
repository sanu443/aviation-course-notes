🧭 Path: [KB](../../../INDEX.md) › [Meteorologie](../INDEX.md) › [11. Analiza de vreme și prognoză](INDEX.md) › 11.5.2. Mesajul METAR (Meteorological Aerodrome Report)

> Sursă: `AR-NCM-ATO/AR-NCM-ATO.md` liniile 4323–4436 · 0 figuri

#### 11.5.2. Mesajul METAR (Meteorological Aerodrome Report)

**ATENȚIE! : O variație a mesajului de tip METAR o reprezintă mesajul SPECI (SPECIAL REPORT). Acest tip de mesaj este emis și va înlocui METAR-ul dacă condițiile meteo au suferit schimbări majore în timpul observației de rutină. Acest tip de mesaj este valabil și în cazul unor deteriorări, dar și îmbunătățiri de condiții meteo.**

Abrevierea METAR provine de la METeorological Aerodrome Report. METAR-ul conține un mesaj codat legat de vremea actuală la un aerodrom specific. Aceste mesaje sunt emise la fiecare jumătate de oră între orele de operare ale unui aerodrom.

METAR-urile sunt rapoarte periodice de aeroport. Multe aeroporturi procedează astfel: condițiile metereologice sunt observate și notate la fiecare oră sau jumătate de oră și sunt eliberate în mod regulat cu abrevierea METAR sau SA ( suprafață actuală ). Este folosit un cod aproape identic cu cel al TAF-urilor, cu câteva diferențe.

În continuare prezentăm descifrarea mesajului METAR prezentat mai jos:

##### **LROP 181015 24003MPS 9999 BKN030 27/22 Q1017 NOSIG**

*Prima grupă* (**LROP**) reprezintă codul stației de aerodrom (aeroport) care l-a emis (**LROP: L** reprezintă Europa; **R** reprezintă România și **OP** este aeroportul Otopeni).

*Grupa a doua* indică ziua (**181015**), ora și minutul când a fost efectuată observația meteorologică. Ora este indicată mereu drept timpul UTC și este uneori însoțită de litera **Z (zulu)** ce indică acest lucru.

În exemplul prezentat, ziua este 18, ora este 10 și minutul este 15.

*Grupa a treia* (**24003**) reprezintă codificarea direcției și intensității vântului. Primele trei cifre indică direcția magnetică a vântului (din 10<sup>0</sup> în 10<sup>0</sup>), iar ultimele două intensitatea vântului în m/s.

În exemplul prezentat vântul suflă din 240<sup>0</sup> cu 3m/s. Această valoare a intensității valorii

vântului este luată drept media pe o perioadă de 10 minute. Dacă o rafală ce depășește 10 noduri față de valoarea medie este resimțită în această perioada de 10 minute, acest lucru va fi menționat în METAR folosind litera G.

De asemenea dacă vântul este variabil, acest lucru va fi indicat în METAR folosind abrevierea **VRB**.

*Grupa a patra* (**9999**) se referă la vizibilitatea orizontală pe aerodrom. Este codificată cu 4 cifre și ne dă direct valoarea vizibilității în metri. (Exemplu: 7500 reprezintă o vizibilitate de 7500 de metri).

Până în 10 kilometri, vizibilitatea este măsurată în metri. Vizibilitatea mai mică de 50 metri este însoțită prin codul **0000**.

În unele situații vizibilitatea pe pistă este dată în METAR sub formă de **RVR**(runway visibility range). Aceasta este menționată doar când este sub 1500m. Dacă vizibilitatea RVR este mai mare de 1500 m atunci aceasta este menționată cu litera P în față (**P1500**). Dacă această vizibilitate are tendința să crească, litera U va fi poziționată după valoarea vizibilității. Dacă aceasta are tendința să scape, vom adaugă litera D. Litera N semnifică inexistența vreunui trend anume al vizibilității.

În exemplul prezentat grupa **9999** este codificarea vizibilităților mai mari de 10 km.

*Grupa a cincea* (**BKN 030**) codifică nebulozitatea (gradul de acoperire cu nori), tipul norilor și plafonul (baza) acestora. Nebulozitatea poate avea următoarele coduri:

|             |          |            |
|-------------|----------|------------|
| <b>FEW1</b> | <b>—</b> | <b>2/8</b> |
| <b>SCT3</b> | <b>—</b> | <b>4/8</b> |
| <b>BKN5</b> | <b>—</b> | <b>7/8</b> |
| <b>OVC</b>  | <b>-</b> | <b>8/8</b> |

În exemplul nostru avem o acoperire de 5/8 cu nori alții decât CB sau Cu congestus (TCU).

Baza norilor este prezentată drept 3 cifre indicând sutele de picioare. Această valoare într-un METAR este întotdeauna indicată raportându-ne la QFE.

Dacă cerul este acoperit la verticala aerodromului din alte motive ce nu țin de plafonul de nori, sau dacă acesta nu poate fi clar determinat, atunci se va adauga în METAR abrevierea **VV** urmată de 3 cifre ce reprezintă sutele de picioare.

Ultimile trei cifre ale grupei indică înălțimea bazei în picioare (feet).

În situația prezentată, norii se află la o înălțime de 900m.

În *grupa a șasea* (**27/22**) ni se dau indicații privind temperatura aerului la pragul pistei și temperatura punctului de rouă.

În exemplul prezentat, temperatura aerului este de 27°C, iar cea a punctului de rouă, de 22°C.

*Grupa a șaptea* (**Q1017**) ne dă presiunea QNH (vezi Cap.Navigație) în hPa.

*Ultima grupă* ne avertizează despre evoluția situației meteo la aerodrom.

În exemplul nostru, **NOSIG** înseamnă că nu se prevăd modificări ale situației meteo pentru următorul interval (NO SIGnificant).

Deoarece o decodificare completă (pentru toate variantele posibile) a unui mesaj METAR necesită cunoștințe care depășesc nivelul de pregătire urmărit în această lucrare, considerăm suficiente informațiile prezentate.

Pentru mai multe informații va rugăm să va adresați serviciilor meteo și/sau trafic aerian, obligația acestor servicii fiind de a decodifica și transmite acest mesaj în clar piloților.

##### Utilizarea **CAVOK**

Abrevierea CAVOK înseamnă „Clouds and Visibily are OK”.

Atunci când următoarele condiții meteorologice apar simultan la momentul observației:

- vizibilitatea orizontală este 10 km sau mai mult (raportată conform prevederilor anterioare);
- nici un nor sub 1500 m (5000 ft) sau sub altitudinea minimă de sector dacă această este mai mare de 1500 m și niciun nor Cumulonimbus;
- niciun fenomen meteorologic seminificativ pentru aviație

Informațiile asupra vizibilității orizontale, RVR-ului, fenomenelor meteorologice de timp prezent și nebulozitatii, înălțimii bazei norilor și tipului norilor trebuie să fie înlocuite în toate mesajele meteorologice de termenul "**CAVOK**".

##### Alte abrevieri ce pot fi întâlnite într-un mesaj meteorologic:

În mesajele regulate și speciale de observații meteorologice difuzate pe plan local și în mesajele METAR și SPECI, următoarele fenomene meteorologice recente, adică fenomenele meteorologice care au fost observate la aerodrom în ultima oră sau în intervalul de timp de la ultimul mesaj regulat de observații meteorologice dacă acesta este mai mic de o oră, dar nu mai sunt prezente în momentul observației trebuie să fie raportate ca informații suplimentare folosindu- se maxim trei grupe:

- Precipitații care îngheață REFZDZ, REFZRA
- Precipitații moderate sau puternice REDZ, RERA, RESN, RESG, REPL, (inclusiv aversele) RESHRA, RESHSN, RESHGR, RESHGS
- Transport de zăpadă la înălțime REBLSN
- Furtună de praf, furtună de nisip REDS, RESS
- Trombă (terestră sau marină) REFC
- Cenușă vulcanică REVA

În mesajele regulate și speciale de observații meteorologice difuzate pe plan local următoarele fenomene meteorologice sau combinații ale acestora trebuie să fie raportate ca informații suplimentare:

- Nori Cumulonimbus CB
- Oraj TS
- Turbulență moderată sau puternică MOD TURB, SEV TURB
- Forfecarea vântului WS
- Grindină GR
- Linie de gren puternică SEV SQL
- Givraj moderat sau puternic MOD ICE, SEV ICE
- Precipitații care îngheață FZDZ, FZRA

- Unde orografice puternice SEV MTW
- Furtună de praf, furtună de nisip DS, SS
- Transport de zăpadă la înălțime BLSN
- Trombă (terestră sau marină) FC

Localizarea fenomenelor meteorologice trebuie să fie indicată. Dacă este necesar trebuie să fie incluse informații suplimentare în limbaj clar abreviat.
