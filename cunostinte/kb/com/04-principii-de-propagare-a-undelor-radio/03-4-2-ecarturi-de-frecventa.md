🧭 Path: [KB](../../../INDEX.md) › [Comunicații](../INDEX.md) › [4. Principii de propagare a undelor radio](INDEX.md) › 4.2 Ecarturi de frecvență

> Sursă: `AR-NCCOM-ATO/AR-NCCOM-ATO.md` liniile 2145–2206 · 2 figuri

### 4.2 Ecarturi de frecvență

Gama de frecvențe folosită pentru radiocomunicații este cuprinsă între 3 KHz și 300 Ghz și este împarțită în 8 benzi:

| Nr. | Domeniul de frecvență | Denumire                        | Simbolizare romană engleza |     | Aplicații                                                      |
|-----|-----------------------|---------------------------------|----------------------------|-----|----------------------------------------------------------------|
| 1   | 3 - 30 KHz            | Unde miriametrice               | FJF                        | VLF | Radiocomunicații, radionavigație                               |
| 2   | 30-300 KHz            | Unde kilometrice (unde lungi)   | JF                         | LF  | Radiodifuziune (UL) și aplicații industriale                   |
| 3   | 300 KHz - 3 Mhz       | Unde hectometrice (unde medii)  | MF                         | MF  | Radionavigație, radiodifuziune și radiocomunicații             |
| 4   | 3- 30 Mhz             | Unde decametrice (unde scurte)  | IF                         | HF  | Radiocomunicații profesionale, radiodifuziune                  |
| 5   | 30-300 MHz            | Unde metrice (unde ultrascurte) | FIF                        | VHF | Televiziune, radiocomunicații, radionavigație, radiodifuziune. |
| 6   | 300 MHz - 3 Ghz       | Unde decimetrice                | UIF                        | UHF | Televiziune, radionavigație, radiodifuziune prin satelit.      |
| 7   | 3- 30Ghz              | Unde centrimetrice              | SIF                        | SHF | Radiodifuziune prin satelit, radiocomunicații, radar           |
| 8   | 30-300 Ghz            | Unde milimetrice                | ELF                        | EHF | Radar, radiocomunicații prin satelit                           |

Cea mai folosită gamă de frecvențe în aviație este VHF (30 Mhz - 300 Mhz). O carateristică de bază a trasmisilor VHF este că se pot transmite direct (line of sight) cu o acuratețe foarte mare între aeronave și stații de sol și între aeronave aflate în zbor. Pentru comunicații voce se folosește ecartul 118.00 Mhz - 135.95 MHz, iar pentru mijloacele de navigație (VOR, ILS) 108.00 Mhz - 117.95 MHz.

![Technical illustration: VHF communication reception range from a ground station to aircraft over a mountain.](../../../AR-NCCOM-ATO/ddcdc1712375261ba1d89165fdf12aa6_img.jpg)

The diagram illustrates VHF communication. A ground station on a mountain is labeled "Stație la sol". It transmits a red signal to two aircraft in flight. One aircraft is in the "Recepție VHF" zone, while the other is in the "Fără recepție VHF" zone. The mountain is labeled "Munți".

Recepție VHF

Munți

Fără recepție VHF

Stație la sol

Recepție VHF

Technical illustration: VHF communication reception range from a ground station to aircraft over a mountain.

Undele radio VHF se pot propaga pe distanțe mărite atunci când:

- Elevația stației care emite este mărită
- Nu există obstacole care să blocheze trasmisia undele (munți, obstacole etc.)

Raza de acțiune a unei stații VHF poate fi calculată cu formula:

$$\text{Raza în mile nautice} = 1.25(\sqrt{h_1} + \sqrt{h_2})$$

$h_1$ = altitudinea aeronavei

$h_2$ = elevația staței de sol

#### Propagarea unelor radio pe distanțe mari

Pentru distanțe mai mari, cum ar fi zonele oceanice sau regiuni din India sau Africa se folosesc undele scurte (HF) și comunicarea prin satelit.

![Technical illustration: Satellite and ground relay communication system for an aircraft.](../../../AR-NCCOM-ATO/453a1dc18dd2dd3334d19f453b04d11b_img.jpg)

A technical illustration showing a communication system for an aircraft. The aircraft is on the left, and a satellite is in the sky above it. Red lines represent the communication links. One link goes from the aircraft to a ground relay station labeled "Releu la sol". Another link goes from the satellite to a ground station labeled "Stația de sol ATS". A dashed yellow line represents the direct line of sight between the aircraft and the ground station.

Releu prin satelit

Releu la sol

Stația de sol ATS

Technical illustration: Satellite and ground relay communication system for an aircraft.
