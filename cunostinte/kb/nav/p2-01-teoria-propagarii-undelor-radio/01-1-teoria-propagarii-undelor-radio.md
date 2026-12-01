🧭 Path: [KB](../../../INDEX.md) › [Navigație](../INDEX.md) › [1. Teoria propagării undelor radio](INDEX.md) › 1. Teoria propagării undelor radio

> Sursă: `AR-NCN-ATO/AR-NCN-ATO.md` liniile 5923–6006 · 2 figuri

## PARTEA 2: RADIONAVIGAȚIE

### 1. Teoria propagării undelor radio

Sistemele radio și radar reprezintă în prezent o parte integrantă esențială a aviației, fără de care operațiunile de transportul aerian modern nu ar putea avea loc la intensitatea actuală. În primii ani ai aviației, aeronavele se zburau în condiții de vedere a solului iar zborul pe timp de noapte, în nori sau deasupra mărilor era imposibil. Pe măsură ce complexitatea aeronavelor a crescut, a devenit necesară proiectarea unor sisteme de navigație pentru a putea permite aeronavelor să opereze fără a fi nevoie să vadă permanent solul.

Primele sisteme erau, după standardele moderne, foarte banale și foarte imprecise. Acestea furnizau o acuratețe acceptabilă pentru zboruruile peste uscat iar peste oceanu erau limitate.

În contextul undelor radio, termenul propagare înseamnă felul în care undele radio se deplasează prin atmosferă. Benzi de frecvență diferite utilizează diferite căi de propagare prin atmosferă, calea propagării determinând adesea utilizarea unei anumite benzi de frecvență și alocarea ei fie către sistemul de comunicație, fie către sistemul de navigație. De asemenea, căile de propagare diferite asociate anumitor frecvențe pot impune limitări ale utilizării acestor frecvențe.

#### Factori ce afecteaza propagarea

Există câțiva factori ce afectează propagarea undelor radio și vor trebui luați în considerare atunci când se discută căile de propagare:

*Atenuarea* este termenul dat pierderii puterii semnalului într-o undă radio atunci când pleaca din transmițător. Există două aspecte ale atenuării:

1. Absorbția: pe măsura ce unda radio se îndepărtează de sursă, energia sa este absorbită și împraștiată de moleculele de aer, vaporii de apă, particulele de praf, picăturile de apă, vegetație, suprafața Pământului și ionosfera. Efectul acestei absorbții crește odată cu creșterea frecvenței și este un factor foarte important peste 1000 MHz.
2. Legea rădăcinii pătrate. Radiația electromagnetică de la o antenă se împraștie sub formă sferică, drept urmare, puterea disponibilă scade cu creșterea distanței de la transmițător.

*Interferențele statice:* În atmosferă există o cantitate mare de electricitate statică generată de fenomenele meteo, activitatea umană și geologică. Efectul interferenței statice este mai mare la frecvențe joase iar la VHF și peste, efectul interferențelor este în general neglijabil.

*Puterea.* O creștere a puterii unui transmițător va crește raza de acoperire, în limitele legii rădăcinii pătrate. Astfel, pentru a dubla raza de acoperire a unui transmițător radio, va fi nevoie ca puterea să crească de 4 ori.

*Sensibilitatea receptorului.* Dacă zgomotul intern al unui receptor poate fi redus, atunci receptorul va fi capabil să proceseze semnale mai slabe crescând astfel eficiența razei de acoperire la care un semnal utilizabil poate fi captat.

#### 1.1 Antenele

Antenele reprezintă un mijloc prin care energia radio este radiată sau primită. Tipul antenei folosite va fi determinat de funcția pe care sistemul radio o are de îndeplinit.

![Photo: Tail section of an airplane with a vertical stabilizer and rudder.](../../../AR-NCN-ATO/81b2247e051d5dfb3d34393f32ae4cfc_img.jpg)

A close-up photograph of the rear section of a white airplane, showing the vertical stabilizer (tail) and the rudder. The rudder is mounted on the horizontal stabilizer. The plane is parked on a dark asphalt surface with yellow markings, and a grassy area is visible in the background.

Photo: Tail section of an airplane with a vertical stabilizer and rudder.

![Photo: Large parabolic satellite dish antenna on a tower against a blue sky.](../../../AR-NCN-ATO/2bc6e66f155ae18ca6f5689c23cf800c_img.jpg)

A large, white, parabolic satellite dish antenna is mounted on a tall, white, multi-tiered tower. The dish is tilted at an angle, and its support structure is visible. The background shows a line of green trees under a blue sky with light clouds.

Photo: Large parabolic satellite dish antenna on a tower against a blue sky.

Fig. 10.1

Reciprocitatea este o proprietate fundamentală a antenelor, prin care caracteristicile electrice ale acestora, descrise în secțiunea următoare, cum ar fi câștigul, diagrama de directivitate (diagramă de radiație), impedanța, lărgimea de bandă, frecvența de rezonanță și polarizarea sunt aceleași, indiferent dacă antena transmite sau primește semnale. De exemplu, "diagramă de recepție" (sensibilitatea în funcție de direcție) a unei antene atunci când ea este utilizată pentru recepție este identică cu diagrama de radiație a antenei, atunci când ea funcționează ca un emițător. Aceasta este o consecință a teoremei reciprocității, din electromagnetism. Prin urmare, în discuțiile despre proprietățile antenei nu se face de obicei distincție între terminologia de recepție sau emisie, iar antena poate fi privită fie că emițător, fie că receptor, după cum una sau altă situație este mai convenabilă.

O condiție necesară pentru proprietatea de reciprocitate menționată mai sus este faptul că materialele din antenă și mediul de propagare sunt liniare și reciproce. Reciproc (sau bilateral), înseamnă că materialul are același răspuns la un curent electric sau câmp magnetic într-un sens, ca și în sensul opus. Majoritatea materialelor folosite în antene îndeplinesc aceste condiții, dar unele antene de microunde utilizează componente de înaltă tehnologie,

cum ar fi izolatori și circulatoare, realizate din materiale non-reciproce, cum ar fi ferită sau granatul. Acestea pot fi folosite pentru a conferi antenei un comportament diferit la recepție față de cel de la emisie, fapt ce poate fi util în aplicații cum ar fi radarul.

Antenele sunt caracterizate printr-o serie de măsurători de performanță, pe care un utilizator le-ar putea lua în calcul în selecția sau proiectarea unei antene pentru o anumită aplicație. Cea mai importantă dintre acestea se referă la caracteristicile direcționale (cum sunt ele descrise în diagrama de directivitate a antenei): câștigul. Chiar și în antenele omnidirecționale (sau slab direcționale), câștigul poate fi adesea crescut prin concentrarea puterii acestora în direcții orizontale, sacrificând puterea radiată spre cer și pământ. Câștigul în putere al antenei (sau, simplu, "câștig") se ia, de asemenea, în considerare la eficiența antenei și este de multe ori principala mărime caracteristică a acesteia. Antenele rezonante sunt folosite în jurul unei frecvențe particulare de rezonanță; o antenă trebuie, prin urmare, să fie construită corespunzător gamei de frecvență a aplicației destinate. O formă de construcție particulară a antenei va prezenta o impedanță particulară în punctul de alimentare. În timp ce acest lucru poate afecta alegerea unei antene, impedanța antenei poate fi adaptată nivelului de impedanță dorit al unui sistem prin utilizarea unei rețele de adaptare, menținând în același timp celelalte caracteristici (exceptând o posibilă pierdere de eficiență).

Deși acești parametri pot fi măsurați în principiu, astfel de măsurători sunt dificile și necesită echipamente foarte specializate. Dincolo de acordul unei antene de transmisie cu ajutorul unui măsurător al raportului de unde staționare, utilizatorul tipic depinde de previziuni teoretice bazate pe proiectarea antenei sau cu privire la cererile furnizorului. O antenă transmite și recepționează unde radio, cu o anumită polarizare, care poate fi reorientată în multe (dar nu toate) cazuri prin înclinarea axei antenei. Dimensiunea fizică a unei antene este de multe ori o problemă practică, în special la frecvențe joase (lungimi de undă mai mari). Antenele foarte direcționale trebuie să fie semnificativ mai mari decât lungimea de undă. Antenele rezonante folosesc un conductor, sau o pereche de conductoare, fiecare fiind lung de aproximativ un sfert din lungimea de undă. La antenele care trebuie să fie foarte mici în comparație cu lungimea de undă, eficiența este sacrificată și ele nu pot fi foarte direcționale. Din fericire, la frecvențe mai mari (UHF, microunde) compromisurile privind performanța pentru a obține o dimensiune fizică mai mică nu sunt de obicei necesare.

#### 1.2 Undele radio

Undele radio sunt unde electromagnetice utilizate în special pentru transmisii de radio și televiziune, cu frecvențe de la câțiva kilohertzi până la câțiva gigahertzi (1 GHz =  $10^9$  Hz). În anumite aplicații speciale însă domeniul de frecvențe poate fi mult extins.

Uniunea Internațională a Telecomunicațiilor, forul care reglementează telecomunicațiile prin unde radio, stabilește prin convenție limita superioară a frecvenței undelor radio la 3.000 GHz.

La diferite frecvențe, undele radio se propagă prin atmosferă prin diferite mecanisme sau moduri:

| Tipul frecvenței | Frecvența    | Lungimea undei    |
|------------------|--------------|-------------------|
| ELF              | 3-30 Hz      | 100,000-10,000 km |
| SLF              | 30-300 Hz    | 10,000-1,000 km   |
| ULF              | 0.3-3 kHz    | 1,000-100 km      |
| VLF              | 3-30 kHz     | 100-10 km         |
| LF               | 30-300 kHz   | 10-1 km           |
| MF               | 300-3000 kHz | 1000-100 m        |
| HF               | 3-30 MHz     | 100-10 m          |
| VHF              | 30-300 MHz   | 10-1 m            |
| UHF              | 300-3000 MHz | 100-10 cm         |
| SHF              | 3-30 GHz     | 10-1 cm           |
| EHF              | 30-300 GHz   | 10-1 mm           |
| THF              | 0.3-3 THz    | 1-0.1 mm          |

Dintre aceste frecvențe unele sunt folosite în domeniul aviației atât pentru comunicații de tip voce cât și pentru radionavigație:

Mobil aeronautică 118 - 136 MHz

Navigație aeronautică VHF 74.8 - 75.2 MHz, 108 - 118 MHz
