# Limbaj obișnuit → termenii cursului

Folosit de `tools/kb.py` la căutare. Un rând: `cuvinte din întrebare => termeni din curs @adresă`.
Toate cuvintele din stânga trebuie să apară în întrebare (orice ordine, fără diacritice; `/` = variante; `*` = început de cuvânt).
`@adresă` (opțional) ridică acele fișiere. Fără partea dreaptă: expresia exactă e ignorată.

## Umplutură
- pas cu pas =>
- in general =>
- pe scurt =>

## Meteo
- nor/nori/norul furtuna/tunete/fulger* => cumulonimbus oraj oraje @met/08 @ppz/03/20
- furtuna/furtuni/tunete/tuna/fulger*/trasnet* => oraj oraje cumulonimbus
- gheata/ingheat*/inghet* => givraj
- ingheat*/gheata carburator* => givrajul carburatorului încălzirea @ppz/03/16 @met/07/02
- gheata/ingheat* aripi/aripa/aripile/avion* => givraj celulei polei chiciură @met/07 @ppz/03/16
- moderat givraj* => intensitatea givrajului
- apa aer givraj* => intensitatea givrajului cantitate de apă @met/07/01
- ceata/ceaţa => ceață radiație advecție vizibilitate @met/05/06
- vremea/vreme/meteo afla/aflu/prognoz*/verific* => METAR TAF prognoză informare meteorologică
- vremea/vreme rea/proasta/strica => fenomene periculoase deteriorarea condițiilor meteorologice
- nori/nor/norii intru/intrat/prins/nimer* => deteriorarea condițiilor meteorologice sub valorile VMC dezorientare spațială @la/p1-05/04 @pu/07/01
- nori/nor distanta/departe/aproape => minime VMC distanța față de nori vizibilitate @la/p1-05/04
- nori tipuri/feluri/numesc => clasificarea norilor cumulus stratus cirrus
- ce bate/sufla vant* => gradient baric forța Coriolis @met/04
- aer/aerul cald ridica/urca => convecție instabilitate
- presiune* scade altitudine/inaltime/urc => variația presiunii cu altitudinea
- frig/temperatura sus/inaltime/altitudine/inalt => gradient termic temperatura scade

## Instrumente
- cat/cum/stiu sus/inalt/inaltime/altitudine => altitudine altimetru @met/10 @cga/09/05
- arata/indica altitudine/inaltime/altitudinea/inaltimea => altimetru QNH QFE
- viteza arata/masoara/indica => vitezometru tub Pitot @cga/09
- culori*/arce*/dung* vitezometru* => arc alb verde galben linie roșie VNE VFE VNO @cga/09/07 @cga/09/08
- busola => compas magnetic
- pitot infundat/blocat/astupat => priza totală presiune eroare vitezometru
- bec/becul/lampa => lampă avertizare indicator
- bec/becul/lampa rezerva => lampa de rezervă combustibil fuel reserve warning lamp

## Motor, sisteme
- benzin* => combustibil carburant fuel
- arde/mananca/consuma/bea combustibil*/benzin*/ora => consum combustibil fuel consumption
- maneta/manet* gaz/acceleratie => maneta de gaze
- cauciuc* => pneuri pneu roți tyre wheel inflation pressure
- pneu* => roți wheel inflation pressure
- presiune* roti/roata/pneu*/cauciuc* => wheel inflation pressure presiune roți
- roti/roata/rotile => tren de aterizare
- schimb* ulei* => uleiul trebuie schimbat filtru
- paraz*/brui*/pacan* radio => interferențe ecranarea supresoare @cga/08/04
- ecranare/ecranat => protecție împotriva interferențelor ecranarea @cga/08/04
- baterie*/bateria mort*/moarta/descarcat* => bateria descărcată alternator
- curent* pana/defect*/ramas/pica => defecțiuni electrice alternator baterie
- motor* mort/moare/oprit/opreste/cedeaza/stricat*/pica/cade => pană de motor cedarea motorului aterizare forțată engine failure
- motor* fara compresor/turbo => ne-supraalimentat
- motor* putere altitudine/ft/sus/inaltime/6000 => puterea motorului ne-supraalimentat altitudine
- pornesc/porneste/pornire/pornit motor* => pornirea motorului engine starting @savannah/07
- foc/incendiu/arde/flacari motor* => incendiu la motor engine fire
- fum => incendiu foc

## Zbor
- zboara/zboare/zbura avionul/avion ce/cum => forța portantă portanță profil aerodinamic @pz/03 @pz/02
- tine/tin aer avion* => forța portantă portanță @pz/03
- cade/cad/prabus*/pica avion* => angajare viteza limită vrie
- angaj* => viteza limită unghi critic incidență stall
- inclin* aripa cade/cad => angajare asimetrică vrie
- vireaz*/vira/intorc/intoarc*/coti avion* => viraj eleroane direcție
- greu/grea/greutate lung*/decol* => masa decolare distanță
- incarc*/bagaj*/pun/pune greutate*/greu/spate => centraj încărcare centru de greutate
- bagaj* savannah => maximum luggage weight bagaje maximum @savannah/02/05 @savannah/02/06
- planez/planeaza/planeze => zbor planat finețe @pz/11 @ppz/02/09
- ajung/departe/zbor motor* oprit/opreste/mort/moare/fara => finețe zbor planat distanță @pz/11 @ppz/02/09
- vant* lateral* => componenta de vânt lateral crosswind
- scutur*/zgaltai*/hurduc* => turbulență
- flaps*/voleti => hipersustentație flaps volet
- franez/franare => frâne distanța de aterizare

## Radio
- ajutor radio/strig*/striga/cer/cere => mesaj de pericol MAYDAY urgență PAN PAN @com/03/01 @com/03/02
- radio*/statia strica*/defect*/merge/cazut/mort => pierderea legăturii radio întreruperea comunicațiilor 7600 @com/03/03 @com/02/03
- pana radio* => pierderea legăturii radio întreruperea comunicațiilor 7600 @com/03/03 @com/02/03
- aud/aude/raspund* turn*/radio/nimeni => pierderea legăturii radio întreruperea comunicațiilor @com/03/03
- turn* lumin* => semnale luminoase verde roșu intermitent @la/p1-10/04 @com/03/05
- lumin* clipeste/clipitoare/palpaie => intermitent semnale luminoase
- litere*/alfabet* spun/rostesc/radio/pronunt* => alfabetul fonetic @com/02
- turn* vorbesc/vorbi/spun/zic => frazeologie convorbire turn de control @com/02
- cod* transponder => squawk 7500 7600 7700
- deturnat/rapit* => intervenție ilicită 7500

## Reguli
- jos/joasa/inaltime/inalt oras*/sat/sate/case/oameni => înălțimi minime VFR zone dens populate @la/p1-05/04
- acte/actele/documente/hartii avion/mine/bord/zbor => documentele obligatorii la bordul aeronavelor certificat de înmatriculare navigabilitate licență
- prioritate/trece/cedeaza/intai cine => prioritatea de trecere SERA.3210 @la/p1-05/02
- varsta/ani pilot*/licent*/curs* => vârsta minimă solicitant licență @la/p1-03/02 @la/p2-02/02
- ore licent*/carnet*/brevet*/permis* => experiență ore instruire de zbor licență @la/p1-03 @la/p2-02
- carnet*/brevet*/permis* => licență de pilot
- cifre*/numere*/numar* pist* => marcaje de identificare a pistelor @la/p1-10/05
- pasager*/prieten* duc/iau/plimb* => privilegii pasageri licență
- accident* anunt/anunta/raport*/fac => notificare accident incident grav @la/p1-11/04
- militar*/vanatoare/intercept* avion* => interceptare semnale de interceptare
- ciorap/maneca/manica vant* => indicator de direcție a vântului mânecă de vânt

## Om
- rau zbor/avion/aer/stomac => rău de mișcare rău de zbor @pu/07/01
- varsa*/vomit*/greata => rău de mișcare rău de zbor @pu/07/01
- urechi*/ureche* infund*/dor/doare/durere/pocn* => barotraumă trompa lui Eustachio urechea medie @pu/06/02
- racit/raceala/raguseala/gripa => răceli tract respirator superior @pu/08/02
- baut/beau/alcool*/bere/vin => alcool consum de alcool ore alcoolemie @pu/08/01 @pu/08/04
- scuba/scafandr*/scufund* => scufundare scufundări azot @pu/08/01
- aer/oxigen/aerul lips*/putin/ajunge sus/inaltime/altitudine => hipoxie oxigen @pu/03
- respir* repede/des => hiperventilație @pu/03
- ametit/ametesc/amet* => hipoxie hiperventilație dezorientare rău de mișcare
- medicament*/pastil* => medicamente @pu/08
- ochelari => vedere ochelari corecție @pu/05
- vad/vede/vedere noapte*/intuneric => vederea nocturnă adaptare bastonașe @pu/05
- obosit/oboseala/dorm* => oboseală somn @pu/09 @pu/10 @pu/08
- frica/panic*/emoti* => stres anxietate @pu/10
- doctor/medic/vizita/medical => certificat medical @pu/02
- doneaz*/donat sange => donare de sânge

## Navigație
- ratacit/ratacesc/pierdut/pierd zbor/drum/fac/reper*/ratacit/ratacesc => procedura în cazul rătăcirii nesigur de poziție stabilirea ariei probabile @nav/p1-10/06 @nav/p1-10/07
- unde sunt/aflu => procedura în cazul rătăcirii poziția @nav/p1-10/06
- ora zulu/utc => timp universal coordonat UTC
- noduri/nod kilometri/km => conversie nod mile nautice
- picioare/picior metri/metru => conversie ft metri
- nord harta/adevarat/magnetic => nord adevărat magnetic declinație
- busola gres*/minte/strica* => erorile compasului deviație @cga/10 @nav/p1-04
- gps => GNSS sateliți GPS @nav/p2-07
- rezerva benzin*/combustibil zi/ziua/noapte*/vfr/obligat* => combustibil 30 de minute 45 de minute VFR @ppz/03/05

## Planificare
- aterizez/aterizare/aterizarea pist* scurt* => distanța de aterizare
- altitudine/inaltime/cald/caldura decol* => altitudine densimetrică distanța de decolare
- cald/caldura/vara => temperatură altitudine densimetrică

## Ortografie și argou
- aquaplaning/hidroplanare => acvaplanarea @cga/05/04
- scantei/scanteie => magnetouri aprindere bujii
- tuseste/sughita motor* => funcționare neregulată pierdere de putere givrajul carburatorului @ppz/03/16
- moaie avion* => viteza limită angajare

## Proceduri operaționale
- vartej*/turbion* avion*/aripa/aripi/aeronav* => turbulența de siaj wake turbulence @po/08
- astept/astepta/asteptat/distanta/separare avion* mare/greu => turbulența de siaj separare 2 minute @po/08
- stingator*/extinctor* => extinctor clase de incendiu @po/03
- fum cabina => fum în cabină incendiu masca de oxigen @po/03
- lovit/lovesc/lovi pasare/pasari => impactul cu păsări birdstrike formular de raportare @po/02
- vesta/veste salvare => vestele de salvare umflare @po/10
- zapada/gheata/zloata pista/piste => pistă contaminată coeficient de frânare @po/11
- lumini/becuri/culoare/culori pista/taxiway/rulare => balize luminoase lumini de semnalizare @po/06 @la/p1-10
