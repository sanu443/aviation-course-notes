🧭 Path: [KB](../../../INDEX.md) › [Comunicații](../INDEX.md) › [4. Principii de propagare a undelor radio](INDEX.md) › 4.3 Proprietățile undelor radio

> Sursă: `AR-NCCOM-ATO/AR-NCCOM-ATO.md` liniile 2207–2310 · 4 figuri

### 4.3 Proprietățile undelor radio

Precum undele de lumină, undele radio interacționează cu mediul prin care se propagă. Ele pot fi reflectate, refractate, absorbite, atenuate sau difractate (împărțite). Gradul în care undele radio sunt afectate de aceste fenomene este în funcție de frecvența cu care undele sunt propagate.

#### Reflexia

Reflexia undelor (asemeni reflexiei dintr-o oglindă) se folosește în sistemele radar, dar este bine de remarcat faptul că undele nu sunt reflectate doar de aeronave și vapoare, ci și de o mulțime de alte obiecte. De exemplu, principiul de funcționare al radarului meteo se bazează pe faptul că undele radio de o anumită frecvență sunt reflectate de picăturile de apă existente în atmosferă.

![Scientific illustration: Comparison of light reflection on a mirror and radar wave reflection on an aircraft.](../../../AR-NCCOM-ATO/8395ccdee8a80af834aca2bdfd7f9a9b_img.jpg)

The diagram illustrates the principle of reflection for light and radar waves. On the left, a red ray of light reflects off a horizontal mirror labeled 'Oglindă'. On the right, two scenarios are shown: 1) 'Impulsuri radar' where a radar antenna on a hill sends a pulse towards an airplane, and the reflected pulse is captured by the antenna; 2) 'Unde radio' where a radio transmitter on a hill sends a wave towards an airplane, and the wave is reflected off the ground and received by the transmitter. Labels include 'Reflexia luminii', 'Impulsuri radar', 'Unde radio', 'Oglindă', 'Antenă radar', 'Unda reflectată de aeronavă este captată de radar', 'Transmitător radio', and 'Undă reflectată de sol'.

**Reflexia luminii**

**Oglindă**

**Impulsuri radar**

**Antenă radar**

Unda reflectată de aeronavă este captată de radar

**Unde radio**

**Transmitător radio**

Undă reflectată de sol

Scientific illustration: Comparison of light reflection on a mirror and radar wave reflection on an aircraft.

#### Refracția

Refracția este modificarea traiectoriei undelor radio atunci când acestea se propagă oblic prin medii cu densitate diferită. Aceasta apare datorită vitezei diferite de propagare (viteza luminii fiind constantă doar în vacuum).

Un astfel de caz de refracție a undelor are loc în ionosferă, unde se află mai multe straturi de gaze ionizate care înconjoară planeta între aprox. 50 km și 500 km altitudine. Diferența de denistate dintre aceste straturi pot modifica traiectoria undelor radio în

asemenea măsură încât ele să ajună înapoi în straturile joase ale atmosferei și chiar la sol. Undele radio de mare frecvență (HF) sunt în special susceptibile acestui fenomen care se numește *refracție ionosferică*.

![Scientific illustration: Illustration of a line with perpendicular tick marks transitioning between two density regions.](../../../AR-NCCOM-ATO/350dece6293a0ac3d4c9e4bf41eefa5d_img.jpg)

Densitate mică

Densitate mare

A diagram showing a red line with perpendicular red tick marks. The line starts in a yellow area labeled 'Densitate mică' and transitions into a green area labeled 'Densitate mare'.

Scientific illustration: Illustration of a line with perpendicular tick marks transitioning between two density regions.

Refracția nu depinde doar de frecvența cu care se propagă undele, ci și se starea ionosferei, care poate varia substantial în timp. Așa că, pentru frecvențele HF, intensitatea semnalului care se întorce către sol poate varia în timp, chiar și de la un minut la altul.

#### Atenuarea undelor radio

Atenuarea este un fenomen care afectează toate semnalele radio și se referă la faptul că intensitatea trasmisilor scade pe măsură ce acestea se îndepărtează de emițător. Pentru a ilustra acest lucru, să ne imaginăm o antenă care emite în toate directive (omni-direcțională). Semnalul va fi emis în sfera de recepție cu o anumită intensitate și pe măsură ce acesta se va propaga semnalul se va reduce progresiv pe măsură ce se va îndepărta de stația care l-a emis. O putere mai mare de transmitere face ca raza de recepție să crească.

![Scientific illustration: Energy propagation from a source to a receiver through a medium.](../../../AR-NCCOM-ATO/10cc1e74f2b71404f021bb8b3cec0ff0_img.jpg)

A diagram illustrating the propagation of energy from a source (Sursa) to a receiver (Raza de receptie). The source is represented by a black triangle with a letter 'A' inside. Energy propagation is shown as blue lines passing through a rectangular medium. The receiver is a blue rectangular surface. The diagram is set within a larger elliptical boundary.

Sursa

Raza de receptie

Propagarea energiei

Scientific illustration: Energy propagation from a source to a receiver through a medium.

#### Căi de propagare ale undelor radio

După ce sunt transmise, undele radio se propagă pe mai multe căi. Cele care ajung la antena receptoare parcurg atât o cale directă (ground waves) cât și indirectă, fiind reflectate de diverse obstacole (munți, dealuri, etc) și refractate înapoi spre Pământ dinspre ionosferă (unde spațiale). O transmisie generează atât unde de suprafață (ground waves) cât și unde spațiale (sky waves), iar măsura în care aceste unde sunt captate de antena receptoare variază în funție de frecvență.

*Undele de suprafață (ground waves)* sunt undele care se propagă aproximativ paralel cu suprafața terestă. Majoritatea transmisiunilor VHF folosesc unde de suprafață (ground waves) deoarece au o claritate sporită. Sunt folosite pentru comunicațile și navigația pe distanțe scurte.

*Undele spațiale (sky waves)* sunt undele care au fost refractate de ionosferă și redirecționate spre suprafața terestră. Gradul în care acestea sunt refractate depinde de frecvența transmisiei, unghiul la care unda intersectează ionosfera și intensitatea ionizării (care variază în timp și în funcție de stratificarea ionoseferei). Transmisile HF emit atât unde de suprafață (ground waves), cât și spațiale (sky waves).

![Scientific illustration: Refraction of radio waves in the ionosphere and critical angle.](../../../AR-NCCOM-ATO/17f0cf80b9c38adb460d4ca836960da7_img.jpg)

A diagram illustrating the refraction of radio waves in the ionosphere. A transmitter on the Earth's surface sends waves that travel directly, are refracted by the ionosphere, and are reflected back to the transmitter. The critical angle is shown where the wave is refracted into the ionosphere and does not return.

Refracția în Ionosferă crește pe măsură ce unghiul de incidență scade

Refracție insuficientă pentru a produce unde spațiale

Ionosfera

Ionosfera

Unghi critic

Unda spațială inițială

Transmițător

Doar unde directe

Fără semnal

Doar unde spațiale

Scientific illustration: Refraction of radio waves in the ionosphere and critical angle.

Distanța dintre stația care emite și punctul unde unda spațială atinge suprafața terestră se numește distanța omisă (skip distance), iar distanța între limita de recepție a undei de suprafață și punctul în care unda spațială atinge suprafața terestră se numește zonă de tăcere (în care nu pot fi recepționate mesaje).
