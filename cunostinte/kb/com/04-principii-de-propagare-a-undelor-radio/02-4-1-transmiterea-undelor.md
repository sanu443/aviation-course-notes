🧭 Path: [KB](../../../INDEX.md) › [Comunicații](../INDEX.md) › [4. Principii de propagare a undelor radio](INDEX.md) › 4.1 Transmiterea undelor

> Sursă: `AR-NCCOM-ATO/AR-NCCOM-ATO.md` liniile 2015–2144 · 6 figuri

### 4.1 Transmiterea undelor

Spre deosebire de undele provocate de aruncarea unei pietre în apă, undele radio se pot transmite pe distanțe mult mai mari, la viteze foarte mari (undele radio se propagă cu viteza luminii - 300.000 km/s) și cu o atenuare redusă. Transmiterea lor se poate descrie cu ajutorul următorilor termeni:

- Lungimea de undă: este distanța pe care o parcurge o singură undă în timpul unui ciclu de transmitere

- Frecvența: este numărul de cicluri complete transmise într-o secundă. De notat faptul că pe măsură ce frecvența crește, lungimea de undă scade.
- Amplitudinea: este diferența dintre un maxim al oscilației și punctul neutru. Cu cât amplitudinea, de exemplu a unei unde sonore este mai mare, cu atât sunetul se aude mai tare.

![Scientific illustration: Definitions of wavelength, amplitude, period, and frequency of a wave.](../../../AR-NCCOM-ATO/d6c377ae3e619ff992bd3647dbf43593_img.jpg)

The diagram illustrates the basic properties of a wave. On the left, a single wave is shown with its wavelength (Lungimea de undă) and amplitude (Amplitudine) labeled. On the right, two waves are shown: one with a period of 1 second (1Hz) and another with a period of 1 second (4Hz). The labels for these properties are in Romanian.

Lungimea de undă

Amplitudine

Amplitudine

1 ciclu complet

Timp (1sec.)

1Hz (un ciclu într-o secundă)

4 cicluri complete

Timp (1sec.)

4Hz (4 cicluri într-o secundă)

Frecventa

Scientific illustration: Definitions of wavelength, amplitude, period, and frequency of a wave.

Undele sonore emise de persoana care vorbește la o stație radio sunt transformate în semnale electrice, transmise ca unde radio ce sunt receptate de o altă stație, unde sunt din nou transformate cu ajutorul difuzoarelor în unde sonore.

![Diagram of a radio transmission and reception system.](../../../AR-NCCOM-ATO/ff7977984f2552f326b2089d7595fff3_img.jpg)

The diagram illustrates the process of radio transmission and reception. On the left, sound waves (labeled 'Unde sonore') are captured by a microphone ('Microfon'). These sound waves are converted into electrical signals and sent to a transmitter ('Transmitător'). The transmitter sends the signals to an antenna of transmission ('Antena de transmisie'). The antenna radiates radio waves ('Unde radio') instantaneously. These radio waves are received by an antenna of reception ('Antena de recepție'). The received signals are sent to a receiver ('Receptor'). The receiver then sends the signals to a speaker ('Difuzor'), which produces sound waves ('Unde sonore').

**Components and Labels:**

- Unde sonore:** Sound waves represented by yellow arcs with purple musical notes.
- Microfon:** Microphone.
- Transmitător:** Transmitter.
- Antena de transmisie:** Antenna of transmission.
- Unde radio:** Radio waves represented by concentric orange circles.
- instantaneu:** Instantaneous.
- Antena de recepție:** Antenna of reception.
- Receptor:** Receiver.
- Difuzor:** Speaker.
- Unde sonore:** Sound waves represented by yellow arcs with purple musical notes.

Diagram of a radio transmission and reception system.

Semnalele electrice generate de microfon în urma detectării undelor sonore fac parte din banda frecvențelor audio (20 - 20.000 Hz), dar ele sunt trasmise ca unde radio la o frecvență mult mai mare (3Mhz - 300 Mhz). Acest lucru înseamnă că înainte ca un semnal audio să fie transmis, el trebuie suprapus unei frecvențe radio, numită undă purtătoare. Această undă este generată de aparatul de radio când este acționat butonul de emisie; atunci microfonul primește semnalul sonor al vocii și îl suprapune cu unda purtătoare. Această combinație este apoi transmisă în eter și este recepționată de stația radio care primește mesajul și înlătură unda purtătoare și trasmite apoi semnalul rămas către difuzor, care îl transformă în informație inteligibilă. Deoarece undele radio se propagă cu viteza luminii, tot acest proces are loc aroape instantaneu.

![Scientific illustration: Comparison of low-frequency audio signals and high-frequency radio waves.](../../../AR-NCCOM-ATO/b387daba28c5aa523b84b26d6ba3d177_img.jpg)

Semnale audio cu frecvență joasă

Unde radio cu frecvență înaltă

The diagram shows two waveforms on a grid. The top waveform is a single cycle of a low-frequency sine wave, labeled 'Semnale audio cu frecvență joasă'. The bottom waveform is a much shorter wavelength sine wave, labeled 'Unde radio cu frecvență înaltă'.

Semnale audio cu frecvență joasă

Unde radio cu frecvență înaltă

Scientific illustration: Comparison of low-frequency audio signals and high-frequency radio waves.

Procesul de suprapunere a semnalului audio cu unda purtătoare poartă numele de modulație. Cele două metode principale de modulație sunt modulație de amplitudine (AM) și modulație de frecvență (FM)

**Modulația de amplitudine (AM)** variază amplitudinea undei purtătoare în funcție de variațile semnalului audio, iar frecvența undei purtătoare rămâne neschimbată.

![Scientific illustration: Comparison of audio signal, carrier wave, and modulated signal transmission.](../../../AR-NCCOM-ATO/21d5baca7c92c95294e649d5f51a569b_img.jpg)

The diagram illustrates three stages of signal transmission:

- Semnal audio**: A single sine wave representing an audio signal. The text below it states "nu poate fi transmis" (cannot be transmitted).
- Undă purtătoare**: A high-frequency sine wave representing a carrier wave. The text below it states "Poate fi transmisă" (can be transmitted).
- Semnal audio suprapus pe undele radio purtătoare**: A modulated signal where the audio signal is superimposed on the carrier wave. The text below it states "Este transmisă" (is transmitted).

The illustration shows a grid of dashed green lines for each signal, with the audio signal in the first panel, the carrier wave in the second, and the modulated signal in the third.

Scientific illustration: Comparison of audio signal, carrier wave, and modulated signal transmission.

**Modulația de frecvență (FM)** variază frecvența undei purtătoare în funcție de variațile semnalului audio, iar amplitudinea unei purtătoare rămâne neschimbată.

![Scientific illustration: Comparison of audio signal, carrier wave, and modulated signal transmission.](../../../AR-NCCOM-ATO/aa6e28822419dba9f22129fee66c9c4c_img.jpg)

The diagram illustrates three stages of signal transmission:

- Semnal audio**: A single sine wave representing an audio signal. The text below it states "nu poate fi transmis" (cannot be transmitted).
- Undă purtătoare**: A high-frequency sine wave representing a carrier wave. The text below it states "Poate fi transmisă" (can be transmitted).
- Semnal audio suprapus pe undele radio purtătoare**: The audio signal is modulated onto the carrier wave, resulting in a new signal. The text below it states "Este transmisă" (is transmitted).

The illustration shows three horizontal boxes with green dashed lines. The first box contains a single sine wave labeled "Semnal audio" and "nu poate fi transmis". The second box contains a high-frequency sine wave labeled "Undă purtătoare" and "Poate fi transmisă". The third box contains a signal with the high-frequency carrier wave modulated by the audio signal, labeled "Semnal audio suprapus pe undele radio purtătoare" and "Este transmisă".

Scientific illustration: Comparison of audio signal, carrier wave, and modulated signal transmission.

Procesul de înlăturare a undei purtătoare se numește demodulație. După acest proces semnalul audio rămas este amplificat și apoi trimis către difuzor.

Stațile radiofonice comerciale folosesc fie modulația prin amplitudine (AM), fie cea prin frecvență (FM) pentru a-și transmite programele. O undă purtătoare poate avea orice frecvență dintr-un anumit ecart de frecvențe. Practic, atunci când cauți un post la radio, de fapt selectezi o astfel de frecvență purtătoare.

![Schematic: Block diagram of a radio transmission and reception system.](../../../AR-NCCOM-ATO/007fefafb4fcbdb7d388209f63a0ba5d_img.jpg)

The diagram illustrates a radio communication system, showing the transmission and reception paths.

**TRANSMITĂTOR (Transmitter):**

- MICROFON**: Transformă undele sonore semnale electrice.
- PPT**: Point-to-Point connection.
- MODULATOR**: Suprapune semnalul audio pe unda purtătoare.
- OSCILATOR DE FRECVENȚĂ RADIO**: Generează unda purtătoare frecvenței radio.

**RECEPTOR (Receiver):**

- Antenă de transmisie**: Sends the signal to the receiver.
- Antena de recepție**: Receives the signal.
- TUNER**: Recepționează semnalul radio.
- DEMODULATOR**: Elimină unda purtătoare.
- AMPLIFICATOR**: Amplifică semnalul audio rămas pentru a fi redat prin difuzor.
- DIFUZOR**: Transformă semnalele audio în unde sonore.

The signal flow is: Microfon → PPT → Modulator → Oscilator de frecvență radio → Antenă de transmisie → Antena de recepție → Tuner → Demodulator → Amplificator → Difuzor.

Schematic: Block diagram of a radio transmission and reception system.
