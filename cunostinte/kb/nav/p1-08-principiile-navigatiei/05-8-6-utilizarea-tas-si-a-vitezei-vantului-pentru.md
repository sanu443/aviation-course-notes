🧭 Path: [KB](../../../INDEX.md) › [Navigație](../INDEX.md) › [8. Principiile Navigației](INDEX.md) › 8.6 Utilizarea TAS și a vitezei vântului pentru determinarea drumului real

> Sursă: `AR-NCN-ATO/AR-NCN-ATO.md` liniile 3703–3842 · 2 figuri

#### 8.6 Utilizarea TAS și a vitezei vântului pentru determinarea drumului real

Unghiul format între linia drumului obligat și direcția vântului se numește unghiul drumului cu vântul (UDV) (măsurat invers, devine UVD). El se măsoară pe ambele părți ale LDO de la  $0^O$  la  $180^O$ .

Unghiul format între axa longitudinală a avionului și direcția vântului se numește unghiul capului cu vântul (UCV) (măsurată invers, devine UVC).

UVC va fi întotdeauna mai mic decât UVD cu valoarea derivei.

Exemplu:

$$CA = 90^\circ; WV = 030^\circ / 60 \text{ Km/h}; TAS = 240 \text{ Km/h}$$

Rezolvând grafic (vezi figura următoare), se obține:  $\Delta v = 11^\circ$ ; GS = 220 Km/h;

$$CA = 79^\circ; UVD = 60^\circ; UVC = 49^\circ;$$

![Technical illustration: Aircraft flight path geometry showing angles, velocities, and altitudes.](../../../AR-NCN-ATO/6116b1a533010c170fc526ec513ba0b8_img.jpg)

The diagram illustrates the flight path of an aircraft from origin O to point A, with subsequent turns and altitudes.

Key elements and angles:

- NA: North arrow pointing upwards.
- VV=30°: Vertical velocity angle.
- CA=79°: Angle between CA and the horizontal.
- DA=90°: Angle between DA and the horizontal.
- $\Delta v=11^\circ$ : Angle between the horizontal and the path from O.
- GS=220 km/h: Ground speed.
- UVC=49°: Angle between UVC and the ALA line.
- C: Intersection of UVC and ALA.
- UVD=60°: Angle between UVD and the LDO line.
- B: Intersection of UVD and LDO.
- LDO: Landing Distance Offset line.
- TAS=240 km/h: True Airspeed.
- WV=60 km/h: Wind velocity.
- A: Destination point.

The aircraft is shown at origin O, with a vertical line NA. The path from O to A is a straight line at an angle of  $\Delta v=11^\circ$  to the horizontal. From A, the path turns to point B, then to point C, and finally to the LDO line. Altitudes ALA and LDO are indicated.

Technical illustration: Aircraft flight path geometry showing angles, velocities, and altitudes.

Fig.7.12

Pentru rezolvarea grafică a triunghiului de navigație al vitezelor se poate proceda și astfel:

În punctul O de pe LDO se aplică vectorul TAS și WV.

Construind paralelogramul forțelor se obține componenta OB care reprezintă GS. Unghiul cuprins între TAS și GS (unghiul AOB) este deriva avionului și trebuie măsurată cu raportorul.

Calcularea capului și a vitezei la sol:

Cunoscând drumul adevărat DA, se poate calcula capul adevărat CA cu ajutorul următoarei formule:

$$CA = DA - (\pm \Delta v)$$

Viteza la sol se obține măsurând pe scara grafică lungimea vectorului OB.

Pentru *rezolvarea analitică* a triunghiului de navigație al vitezelor se folosește Teorema sinusurilor într-un triunghi oarecare. (vezi figura următoare)

![Technical illustration: Vector triangle and aircraft heading geometry diagram.](../../../AR-NCN-ATO/f2486d5031b55e42b300903a716b0a00_img.jpg)

The diagram illustrates the relationship between an aircraft's heading and the resulting ground speed (GS) and true airspeed (TAS) vectors.

**Top Left:** A triangle with sides labeled  $a$ ,  $b$ , and  $c$ . The angles are labeled  $\alpha$ ,  $\beta$ , and  $\gamma$ .

**Bottom Right:** A vector diagram showing an aircraft (yellow and red) at the origin. A vector labeled **TAS** points up and to the right. A vector labeled **GS** points horizontally to the right. The angle between the aircraft's heading and the GS vector is  $\Delta v$ . The angle between the TAS vector and the GS vector is  $180^\circ - \text{UDV}$ . The angle between the TAS vector and the UCV vector is  $\text{UVC}$ . The angle between the UCV vector and the horizontal is  $\text{UCV}$ .

Labels:  $a$ ,  $b$ ,  $c$ ,  $\alpha$ ,  $\beta$ ,  $\gamma$ , TAS, GS,  $\Delta v$ ,  $180^\circ - \text{UDV}$ , UVC, UDV, UCV

Technical illustration: Vector triangle and aircraft heading geometry diagram.

Fig.7.13

##### Rezolvarea analitică a triunghiului de navigație al vitezelor

În relația de mai sus, cunoscând trei elemente, se poate determina cel de-al patrulea. Această relație se poate aplica și la triunghiul de navigație al vitezelor.

Sunt necesare 2 precizări:

- unghiul adiacent al lui UVD este  $180^\circ$  - UVD, iar  $\sin (180^\circ - \text{UVD}) = \sin \text{UVD}$ ;
- unghiul opus vectorului GS este UVC. Relația va deveni:

$$\frac{TAS}{\sin 180 - UVD} = \frac{GS}{\sin UVC} = WV$$

Pentru exemplul din figură se obțin următoarele valori:  $\text{UVD} = 90^\circ - 30^\circ = 60^\circ$

$$\frac{240 \text{ km/h}}{\sin 180 - 60} = \frac{60 \text{ km/h}}{\sin \Delta v}$$

sau

$$\frac{240}{\sin 60^\circ} = \frac{60}{\sin \Delta v}$$

de unde:

$$\sin \Delta v = 0,22, \text{ rezultă} \quad \Delta v = 12^\circ 40'. \text{ GS} = 205,5 \text{ Km/h};$$

$$CA = DA - (\Delta v) = 90^\circ - 12^\circ = 78^\circ.$$

Cunoscând capul adevărat, prin rezolvarea triunghiului de navigație al vitezelor se poate afla capul compas.

Cunoscând declinația magnetică (citită pe hartă) și deviația compasului (citită la bordul aeronavei), capul compas se calculează după formula:

$$CC = CA - (\pm\Delta m) - (\pm\Delta c) - (\pm\Delta v)$$

##### \*Formule de calcul

$$DA = DM + (\pm\Delta m)$$

$$CA = CM + (\pm\Delta m)$$

$$DM = DA - (\pm\Delta m)$$

$$CM = CA - (\pm\Delta m)$$

$$DM = DC + (\pm\Delta c)$$

$$CM = CC + (\pm\Delta c)$$

$$DC = DM - (\pm\Delta c)$$

$$CC = CM - (\pm\Delta c)$$

$$DA = DC + (\pm\Delta c) + (\pm\Delta m)$$

$$CA = CC + (\pm\Delta m) + (\pm\Delta c)$$

$$DC = DA - (\pm\Delta c) - (\pm\Delta m)$$

$$CM = CA - (\pm\Delta m) - (\pm\Delta c)$$

##### \*Relații de calcul între drumuri și capuri

$$CA = DA - (\pm\Delta v)$$

$$CM = DM - (\pm\Delta v) = DA - (\pm\Delta m) - (\pm\Delta v)$$

$$CC = DM - (\pm\Delta c) - (\pm\Delta v) = DA - (\pm\Delta m) - (\pm\Delta c) - (\pm\Delta v)$$

$$DA = CC + (\pm\Delta c) + (\pm\Delta m) + (\pm\Delta v)$$
