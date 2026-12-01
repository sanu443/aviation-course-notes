🧭 Path: [KB](../../../INDEX.md) › [Cunoașterea generală a aeronavei](../INDEX.md) › [6. Motoare - Prezentare generală](INDEX.md) › Starterul (demarorul)

> Sursă: `AR-NCCGA-ATO-A Cunoașterea Generală a Aeronavei - Ed.2 2024/AR-NCCGA-ATO-A Cunoașterea Generală a Aeronavei - Ed.md` liniile 2986–3045 · 1 figuri

##### Starterul (demarorul)

Majoritatea avioanelor moderne de antrenament au un starter electric alimentat de baterie și activat prin răsucirea cheii de aprindere (pornire) din cabina în poziția START.

Pornirea (antrenarea) motorului cu ajutorul starterului necesită un consum foarte mare de curent, acest fapt impunând folosirea unui cablaj de putere (heavy duty). Dacă comutatorul (cheia) de pornire din cabină ar fi conectată direct la circuitul starterului, s-ar impune folosirea aceluiași tip de cablaj și în cabină. Acest fapt ar induce mai multe dezavantaje din care amintim acela privind greutatea suplimentară, o pierdere semnificativă de energie electrică pe lungimea adițională și curenți mari electrici în interiorul cabinei (ceea ce ar introduce un risc suplimentar de incendiu). Pentru a evita aceste dezavantaje, circuitul starterului este comandat din cabină printr-un circuit de curenți slabi constând dintr-un comutator activat de un solenoid (bobină).

Prin punerea cheii de pornire pe poziția START se produce un curent de intensitate scăzută care excită bobina (un electromagnet cu miez mobil). Aceasta acționează un comutator de putere care închide circuitul dedintre baterie și starter, care astfel pune în mișcare motorul.

![Circuit diagram of a car starting system with Romanian labels.](../../../AR-NCCGA-ATO-A%20Cunoa%C8%99terea%20General%C4%83%20a%20Aeronavei%20-%20Ed.2%202024/36893f120533bae3be68e122656b1708_img.jpg)

The diagram illustrates the electrical circuit for a car's starting system. It shows the following components and their connections:

- Buton de contact** (Contact button): A circular switch with a dial labeled "OFF R L BOTH START" and a "PUSH" button. It is connected to the ground on the right side.
- Impamantare** (Ground): Two ground connections are shown, one at the top right and one at the bottom left.
- Solenoid**: A coiled spring component.
- Lumina rosie de avertizare** (Red warning light): A small red circular light.
- Starter (legat la motor)** (Starter (connected to the motor)): A circular starter component.
- Baterie** (Battery): A rectangular battery with a positive (+) and negative (-) terminal.
- Intrerupator pe baza de solenoid** (Solenoid base interrupter): A small switch located at the base of the solenoid.

The circuit path starts from the battery, goes through the contact button, the solenoid, the red warning light, and finally to the starter, with ground connections at the battery and starter.

Circuit diagram of a car starting system with Romanian labels.

În general starterul are un martor(bec) de stare în cabină care semnalizează când acesta este în sarcină. La o funcționare normală, becul se stinge imediat ce cheia revine din poziția START. Dacă releul starterului se blochează în poziția “cuplat”, bendix-ul rămânând în continuare sub curent și după revenirea cheii din poziția de pornire, martorul va rămâne aprins. Mîn această situație motorul trebuie oprit imediat pentru a evita avariile ce pot să apară(deteriorări/mecanice și/sau electrice).

###### *Atenționare:*

*La pornirea motorului rece, presiunea la ulei trebuie să crească la valoarea normală în exploatare în maxim 30 de secsecunde pentru a asigura ungerea motorului (mai repede dacă motorul e cald). În caz contrar, se va opri motorul imediat pentru a evita avarierea acestuiași se va încerca identificarea și remedierea defecțiunii.*

Așa cum am descris anterior, chiulasa fiecărui cilindru este prevăzută cu două bujii.

Pentru pornire este necesară însă una singură.. Pentru acest motiv doar unul dintre magnetouri (de obicei cel stâng) este prevăzut cu un dispozitiv numit cuplaj de impuls. Atunci când cheia de pornire este rotită pe poziția START, magnetoul drept rămâne cuplat la masă, doar cel stâng producând tensiunea necesară alimentării bujiilor din circuitul său. După pornire, cheia revenind pe poziția 1+2, se va activa și sistemul aferent celuilalt magnetou..

Există două limitări constructive ale magnetourilor care influențează semnificativ funcționarea acestora la pornirea motorului:

- a. când se antrenează motorul pentru pornire (fie cu mâna, fie cu starterul alimentat de baterie), acesta se rotește încet - cu aproximativ 120RPM comparativ cu turația de ralanti de 800RPM. Deoarece magnetourile se rotesc la jumătate din viteza arborelui cotit (pentru a produce o scânteie la fiecare două rotații ale arborelui), rotația magnetourilor este de cca 60RPMsau chiar mai puțin. Pentru a genera un curent suficient de puternic care să producă scânteia ce aprinde amestecul este necesară o turație a magnetourilor de aprox. 100-120RPM. De aici rezultă necesitatea introducerii unui dispozitiv suplimentar care să rezolve aceast neajuns.
- b. când motorul funcționează (800-2400RPM este plaja uzuală de valori în operare), scânteia apare la un unghi precis înainte ca pistonul să ajungă în PMS (si începerea timpului de ardere). Acest reglaj este cunoscut ca fiind avansul la aprindere. La pornire, turația fiind foarte mică, e necesară o întârziere a producerii scânteii până când pistonul ajunge sau chiar depășește PMS, în caz contrar aprinderea amestecului poate împinge pistonul prematur producând rotirea arborelui in sens contrar.

Pentru a depăși aceste două limitări au fost dezvoltate dispozitive care să fie încorporate în ansamblul magnetoului, cel mai des folosit în cazul motoarelor de aviație mici fiind cuplajul de impuls. La alte motoare se folosește un alt dispozitiv numit vibrator inductiv sau buzzer.

##### Cuplajul de impuls

Cuplajul de impuls îndeplinește două funcții:

- a. să accelereze mișcarea de rotație a magnetului pentru a ridica parametrii curentului care generează scânteia la bujii;
- b. sa întârzie efectiv momentul aprinderii la turații mici ale arborelui până imediat după ce pistonul depășește PMS, iar după pornire, să permita revenirea la reglajul inițial al aprinderii (puțin înainte de PMS).

Pentru a putea accelera inițial rotația ansamblului, cuplajul de impuls oprește inițial magnetul, deși motorul se rotește, astfel încât energia obținută din rotația inițială este stocată prin tensionarea unui arc. Când se atinge un nivel prestabilit de energie înmagazinată, cuplajul eliberează magnetul care este accelerat de arc.

Astfel se generează un curent suficient pentru a produce scânteia care susține inițial aprinderea. În același mod se întârzie suficient momentul de aprindere pentru ca arderea amestecului să acționeze asupra arborelui in sensul corect.

Odată ce motorul este pornit și funcționează la turația de lucru, magnetul se decuplează de arc, rolul acestuia terminându-se. Scânteia se va produce normal - prin antrenarea directă a magnetului de către motor, iar temporizarea aprinderii revine la valoarea prestabilită de lucru (scânteia se produce puțin înainte de PMS).

De notat este faptul că, întrucât cuplajul de impuls nu depinde de nici o sursă de putere electrică, motorul poate fi pornit manual (prin antrenarea elicei cu mâna).
