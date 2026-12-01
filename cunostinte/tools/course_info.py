"""Hand-written data used by build_indexes.py: one blurb per course and the cross-course topic router.

Router targets are (label, path under kb/) pairs; the path is a chapter folder. Broken targets are reported by
`python tools/build_indexes.py --check`.
"""

COURSE_BLURBS = {
    'cga': 'Celula, materiale, ampenaj, tren de aterizare, motor cu piston și sistemele lui, elice, sisteme electrice '
           'și hidraulice, instrumente de bord, busolă, giroscoape.',
    'com': 'Radiotelefonie VFR: frazeologie, alfabet și cifre, coduri Q, urgență și pericol, pierderea comunicațiilor, '
           'interceptare, propagarea undelor.',
    'la': 'Convenția de la Chicago și anexele 1, 2, 7, 8, 11, 12, 14, 15: licențe, regulile aerului, spațiu aerian, '
          'aerodromuri, AIS, căutare-salvare; ultraușoare în România.',
    'met': 'Atmosferă, presiune, temperatură, vânt, nori, fronturi, givraj, oraje, altimetrie, METAR/TAF, SIGMET/AIRMET.',
    'nav': 'Partea 1 (p1): Pământ, timp, magnetism, hărți, calculator de navigație, navigație VFR. '
           'Partea 2 (p2): VDF, NDB/ADF, VOR, DME, radar, GNSS.',
    'po': 'Proceduri operaționale: definiții (INCERFA, ALERFA, DETRESFA), MEL, păsări, foc și fum, extinctoare, zgomot, incursiuni '
          'pe pistă, marcaje și lumini, microrafale, turbulența de siaj, aterizare de urgență, veste, oxigen, piste contaminate.',
    'ppz': 'Masă și centraj, performanțe la decolare/urcare/aterizare, planificarea zborului (combustibil, NOTAM, AIP, '
           'plan de zbor, meteo, givraj).',
    'pu': 'Factori umani: hipoxie, oxigen, vedere, auz, dezorientare, igienă, procesarea informației, decizii, stres.',
    'pz': 'Aerodinamică: portanță, rezistență, elice, stabilitate, comenzi, zbor orizontal, urcare, coborâre, viraj, '
          'viteză limită, vrie.',
    'savannah': 'Manual de zbor ICP Savannah-S (în engleză): viteze și limite, sisteme, centraj, performanțe, urgențe, '
                'proceduri normale.',
    'ulm': 'Ce cere examenul ULM și cursurile nu conțin: Codul Aerian, autogir, motodeltaplan, motoparapantă, prim ajutor, '
           'plan de zbor ULM. Fiecare afirmație spune sursa: [examen], [curs], [general].',
    'chest': 'Întrebări-grilă de examen (170, cu răspunsul corect) pentru licența de pilot ULM, pe 9 materii; Aeroclubul '
             'României, ediția 2021.',
}

TOPIC_ROUTER = [
    ('Altimeter settings QNH / QFE / QNE, flight levels / calaj altimetric',
     [('met altimetry', 'met/10-altimetrie'), ('cga instruments', 'cga/09-instrumentele-aeronavei')]),
    ('Carburettor icing, airframe icing / givraj',
     [('met icing', 'met/07-givrajul'), ('cga engine', 'cga/06-motoare-prezentare-generala'),
      ('ppz planning', 'ppz/03-planificarea-zborului'), ('po de-icing', 'po/02-proceduri-operationale-speciale')]),
    ('Magnetic compass, variation, deviation / busolă, declinație, deviație',
     [('nav magnetism', 'nav/p1-04-directii-magnetism-si-busola-magnetica'),
      ('cga compass', 'cga/10-magnetism-si-busole')]),
    ('Propeller / elicea',
     [('cga construction, pitch control', 'cga/07-elicea'), ('pz aerodynamics', 'pz/06-elicea-avionului')]),
    ('Flight controls, flaps, trim / comenzi, flaps, compensator',
     [('cga structure', 'cga/04-ampenajul'), ('pz aerodynamics', 'pz/08-comenzile-aeronavei')]),
    ('CG, mass and balance / centraj',
     [('ppz method', 'ppz/01-incarcare-si-centraj'), ('pz stability effect', 'pz/07-echilibrul-avionului'),
      ('Savannah limits', 'savannah/04-weight-and-balance')]),
    ('Stall and spin / pierdere de viteză, angajare, vrie',
     [('pz stall', 'pz/13-viteza-limita'), ('Savannah speeds', 'savannah/03-operating-limitations')]),
    ('Distress, urgency, lost communications / MAYDAY, PAN PAN, pierderea comunicațiilor',
     [('com procedures', 'com/03-proceduri-radio-in-situatii-speciale'),
      ('Savannah emergencies', 'savannah/06-emergency-procedures')]),
    ('Interception of aircraft / interceptare',
     [('com signals', 'com/03-proceduri-radio-in-situatii-speciale'),
      ('la rules of the air', 'la/p1-05-anexa-2-la-conventia-aviatiei-civile-int')]),
    ('Airspace classes, ATS, flight information / clase de spațiu aerian',
     [('la Annex 11', 'la/p1-08-anexa-11-la-conventia-aviatei-civile-int'),
      ('la Annex 2 (VFR minima)', 'la/p1-05-anexa-2-la-conventia-aviatiei-civile-int')]),
    ('Right of way, lights, VFR rules / reguli de prioritate',
     [('la Annex 2', 'la/p1-05-anexa-2-la-conventia-aviatiei-civile-int')]),
    ('Flight plan, NOTAM, AIP, fuel planning / plan de zbor, combustibil',
     [('ppz planning', 'ppz/03-planificarea-zborului'), ('la Annex 15 AIS', 'la/p1-09-anexa-15-la-conventia-aviatiei-civile-in')]),
    ('METAR, TAF, weather charts / analiză și prognoză',
     [('met analysis and forecast', 'met/11-analiza-de-vreme-si-prognoza'),
      ('met SIGMET/VOLMET', 'met/12-emisiuni-radio-meteorologice-pentru-avia')]),
    ('Aerodrome markings, lights, runway distances (TORA, TODA) / aerodromuri',
     [('la Annex 14', 'la/p1-10-anexa-14-la-conventia-aviatiei-civile-in'), ('po markings and lights', 'po/06-marcaje-si-semnale'),
      ('ppz performance', 'ppz/02-performante')]),
    ('Radio wave propagation / propagarea undelor radio',
     [('com', 'com/04-principii-de-propagare-a-undelor-radio'), ('nav', 'nav/p2-01-teoria-propagarii-undelor-radio')]),
    ('Transponder, squawk 7700/7600/7500, SSR radar',
     [('nav radar', 'nav/p2-06-radarul'), ('com special situations', 'com/03-proceduri-radio-in-situatii-speciale')]),
    ('Licences, medical certificate, PPL / licențe, certificat medical',
     [('la Annex 1', 'la/p1-03-anexa-1-la-conventia-de-la-chicago-licen'),
      ('la Romanian licensing', 'la/p2-02-licentierea-personalului-aeronautic-civi'),
      ('pu medical', 'pu/02-obtinerea-unui-certificat-medical')]),
    ('Hypoxia, hyperventilation, oxygen / hipoxie',
     [('pu pressure', 'pu/03-efectele-presiunii-partiale'), ('pu oxygen', 'pu/04-oxigenul'),
      ('po oxygen equipment', 'po/10-proceduri-privind-utilizarea-echipamentu')]),
    ('Spatial disorientation, illusions, vestibular system / dezorientare',
     [('pu hearing and balance', 'pu/06-auzul'), ('pu vision', 'pu/05-vederea')]),
    ('Take-off and landing distance, factors / distanța de decolare și aterizare',
     [('ppz performance', 'ppz/02-performante'), ('Savannah performance', 'savannah/05-performance')]),
    ('ISA, atmosphere / atmosfera standard',
     [('met atmosphere', 'met/01-atmosfera'), ('pu atmosphere', 'pu/01-concepte')]),
    ('Wake turbulence / turbulența de siaj', [('po wake turbulence', 'po/08-turbulenta-de-siaj')]),
    ('Wind shear, microburst / vânt de forfecare, microrafale',
     [('po microburst', 'po/07-microrafale-microburst-si-curentii-de-fo'), ('met wind', 'met/04-presiunea-si-vantul'),
      ('met thunderstorms', 'met/08-oraje')]),
    ('Fire, smoke, extinguishers / incendiu, fum, extinctoare',
     [('po fire and smoke', 'po/03-foc-sau-fum'), ('Savannah emergencies', 'savannah/06-emergency-procedures')]),
    ('Emergency and precautionary landing, evacuation / aterizare de urgență și preventivă',
     [('po emergency landing', 'po/09-aterizarea-de-urgenta-si-aterizarea-prev'),
      ('po life jackets, rafts', 'po/10-proceduri-privind-utilizarea-echipamentu'),
      ('Savannah emergencies', 'savannah/06-emergency-procedures')]),
    ('Runway incursion, runway confusion, taxiing / incursiuni pe pistă, rulaj',
     [('po runway safety', 'po/05-incursiuni-neautorizate-la-pista')]),
    ('Contaminated runway, braking action / pistă contaminată, frânare',
     [('po contaminated runways', 'po/11-contaminarea-pistelor')]),
    ('Gyroscopic instruments / instrumente giroscopice',
     [('cga gyros', 'cga/11-instrumente-giroscopice')]),
]
