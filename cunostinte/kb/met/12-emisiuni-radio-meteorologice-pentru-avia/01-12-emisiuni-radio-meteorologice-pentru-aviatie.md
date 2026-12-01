🧭 Path: [KB](../../../INDEX.md) › [Meteorologie](../INDEX.md) › [12. Emisiuni radio meteorologice pentru aviație](INDEX.md) › 12. Emisiuni radio meteorologice pentru aviație

> Sursă: `AR-NCM-ATO/AR-NCM-ATO.md` liniile 4590–4731 · 0 figuri

# 12. Emisiuni radio meteorologice pentru aviație

Informația meteorologică este un mesaj de observație meteorologică, analiză, prognoză și orice altă descriere referitoare la condițiile meteorologice existente sau prognozate.

### 12.1. AIRMET, SIGMET

**AIRMET** este o informație emisă de un centru de veghe meteorologică referitoare la apariția sau apariția prognozată a unor fenomene meteorologice pe ruta specificată, care pot afecta siguranța zborului la niveluri joase și care nu au fost deja introduse în prognozele emise pentru zborurile la niveluri joase în regiunea de informare a zborului corespunzătoare sau într-o subregiune a acesteia.

Abrevierea **AIRMET** provine de la **AIRmen’s METeorological Information**. Acest mesaj este o descriere a prognozei ce acoperă diferite regiuni și este reînnoit de mai multe ori pe zi. **AIRMET** se folosește pentru aeronave ce zboară maxim până la nivelul FL100.

Împreună cu alte mesaje precum **METAR**, **TAF**, și hărți sinoptice face parte din lista de documente ce un pilot trebuie să le consulte înainte de zbor.

**AIRMET** conține o informare despre condiții meteo ce nu sunt atât de severe precum cele dintr-un **SIGMET**, adesea el face referire la turbulențe moderate, vânt de suprafață mai puternic de 20 km/h,etc.

În concluzie, **AIRMET** reprezintă un instrument de briefing excelent pe parte de condiții meteo. Pentru detalii suplimentare se vor consulta mesajele **TAF** și **METAR**.

#### *Exemplu de AIRMET*

**HNLS WA 080945**

**AIRMET SIERRA UPDATE 1 FOR IFR VALID UNTIL 081600 .**

**NO SGFNT IFR EXP.**

Buletinul **AIRMET** Sierra pentru regiunea Hawaii, emis în dată de 8 a lunii la 0945 UTC. Acesta este primul buletin.

În continuare: actualizarea buletinului **AIRMET** Sierra emis pentru IFR și zbor în munți și este valabil până în a 8-a zi a lunii la ora 1600 UTC.

Nu sunt așteptate condiții de zbor IMC.

**HNLT WA 080945**

**AIRMET TANGO UPDT 1 FOR TURB VALID UNTIL 081600 .**

**AIRMET TURB...HI**

**OVR AND IMT S THRU W OF MT OF ALL ISLANDS.**

**MOD TURB BLW 060. COND CONT BYD 1600Z THRU 22Z.**

Buletinul Tango **AIRMET** pentru regiunea Hawaii, emis în a 8-a zi a lunii, la 0945 UTC. Acesta

este primul. Urmează actualizarea buletinului Tango AIRMET prognozând turbulență și este valabil la 1600 UTC.

Turbulențe moderate în sudul și vestul munților de pe insulă

Turbulența este de așteptat sub 6.000 de picioare MSL. Se estimează că condițiile vor continua peste 1600 UTC până la 2200 UTC.

**SIGMET** este o informație elaborată și comunicată de către centrul de veghe meteorologică asupra apariției sau apariției prognozate a unor fenomene meteorologice pe ruta specificată, care pot afecta siguranța zborului.

Abrevierea SIGMET provine de la **SIG**nificant **MET**eorological Information.

Informațiile **SIGMET** trebuie să fie emise de către un centru de veghe meteorologică și trebuie să constituie o descriere concisă, în limbaj clar abreviat asupra apariției și/sau apariției prognozate a fenomenelor meteorologice pe ruta specificate, care pot afecta siguranță operațiunilor de zbor, precum și evoluția acestor fenomene în timp și spațiu.

Există două tipuri de mesaje SIGMET: convective și non-convective. Mesajele SIGMET convective fac referire la furtuni iar cele non-convective aduc informații despre turbulențe severe sau givraj.

Informațiile **SIGMET** trebuie să fie anulate atunci când fenomenele meteorologice semnalate încetează sau nu mai sunt prognozate să se producă în zonă.

Perioada de valabilitate a mesajului SIGMET trebuie să fie nu mai mult de 6 ore și de preferință nu mai mult de 4 ore.

În cazurile speciale în care sunt emise mesaje SIGMET pentru nori de cenușă vulcanică și cicloni tropicali, acestea trebuie să includă și o prognoza de până la 12 ore peste de perioada de valabilitate specificată la punctul anterior și care să ofere informații cu privire la traiectoria norului de cenușă vulcanică, respectiv a centrului ciclonului tropical.

Informațiile **SIGMET** trebuie să conțină doar elementele descriptive care sunt necesare. În descrierea fenomenelor meteorologice pentru care mesajul SIGMET este emis, trebuie incluse doar elementele descriptive menționate mai sus. Informațiile **SIGMET** cu privire la oraje sau ciclon tropical nu trebuie să includă referiri la turbulență și givrajul care le sunt asociate.

Doar unul din următoarele fenomene trebuie să fie inclus într-un mesaj SIGMET, folosind abrevierile după cum urmează:

La nivele de croazieră subsonică:

##### *Oraje*

- obscurizate OBSC TS
- înglobate în nori EMBD TS
- frecvențe FRQ TS
- linie de vijelie SQL TS
- obscurizate, cu grindină OBSC TSGR
- înglobate în nori, cu grindină EMBD TSGR
- frecvențe, cu grindină FRQ TSGR
- linie de gren, cu grindina SQL TSGR

##### *Ciclon tropical*

- ciclon tropical având o viteză medie a vântului la TC (+ numele. suprafața de 63 km/h (34 kt) sau mai mult ciclonului)

##### *Turbulență*

- turbulență puternică SEV TURB

##### *Givraj*

- givraj puternic SEV ICE
- givraj puternic datorat ploii care ingheață SEV ICE (FZRA)

##### *Unde orografice*

- unde orografice puternice SEV MTW

##### *Furtună de praf*

- furtună de praf puternică HVY DS

##### *Furtună de nisip*

- furtună de nisip puternică HVY SS

##### *Cenușă vulcanică*

- Cenușă vulcanică VA(+numele fără a se ține seama de altitudine) vulcanului dacă este cunoscut)

Viteza de deplasare a fenomenelor meteo este dată în kilometri pe oră sau în noduri. În schimb, dacă fenomenul meteo este staționar, se va folosi codul **STNR**. Dacă apar modificări asupra prognozei existente, în cazul unei intensificări, se va folosi **INTSF**, în cazul unei ameliolări se va folosi abrevierea **WKN**. **NC** se va folosi în caz că nu există informații despre viitoare schimbări.

#### *Exemplu Mesaj SIGMET*

**BOSR WS 050600**

**SIGMET ROMEO 2 VALID UNTIL 051000**

**ME NH VT**

**FROM MLT TO YSJ TO CON TO MPV TO MLT**

**OCNL SEV TURB BLW 080 EXP DUE TO STG NWLY FLOW. CONDS CONTG BYD 1000Z.**

Acest mesaj SIGMET a fost emis pentru regiunea Boston în a 5-a zi a lunii la ora 0600 UTC.

Aceasta este a doua emisie a seriei SIGMET Romeo și este valabilă 4 ore, până la ora 1000 UTC.

Statele afectate de condițiile meteo sunt Maine (ME), New Hampshire (NH) și Vermont

(VT). În cadrul unei zone delimitate de Millinocket, Maine; până la St. Johns, New Brunswick; până la Concord, New Hampshire; spre Montpelier, Vermont; la Millinocket, Maine se anticipează turbulențe severee sub 8000 feet din cauza unei circulații a vântului nort vestic. Se preconizează continuarea condițiilor până la 1000 UTC.

#### *Mesajele SIGMET Speciale*

Numai 2 tipuri de mesaje SIGMET care sunt valabile până la 6 ore. Acestea sunt mesajele SIGMET legate de cenușă vulcanică, datorate de erupții, cât și mesajele SIGMET ce fac referire la cicloni tropicali.

Aceste tipuri de mesaje SIGMET conțin o linie în plus ce face de asemenea referire și la direcția de deplasare a cenușei sau a ciclonului.
