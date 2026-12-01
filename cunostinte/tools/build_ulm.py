"""Rebuild the `ulm` course: every bullet of Completari-examen-ULM.md becomes a fact. Then run build_indexes.py."""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
from build_kb import COURSES, KB, build_course  # noqa: E402

KW = {1: 'Codul Aerian, RACR, AIAS, AACR, investigație, clase de spațiu aerian, transponder, timp bloc, carnet de zbor, parașutiști',
      2: 'autogir, girocopter, rotor, pre-lansator, pre-rotator, motodeltaplan, trapez, pendular, motoparapantă, kill switch, bujii, '
         'magnetou, litrometru, elice',
      3: 'viteză indicată, viteză față de sol, vânt din față, densitate, consum',
      4: 'prim ajutor, first aid, puls, fractură, atelă, hemoragie, coloană, antiseptic, apt de zbor, stres',
      5: 'ISA, treaptă barică, TAF, TEMPO, PROB, baza norilor', 6: 'trafic, ora ceasului, clock position',
      7: 'plan de zbor, type of flight, siaj, delay, T de aterizare, QFE, aterizare preventivă, parașută de rezervă',
      8: 'motoparapantă, cuplu motor, viraj, factor de sarcină, flaps, angajare, centru de presiune, redresare, flare',
      9: 'VHF, 8.33 kHz, MAYDAY, LRCN, TWR, alfabet fonetic'}

build_course(*next(c for c in COURSES if c[0] == 'ulm'), True)
with open(os.path.join(KB, 'ulm', '_manifest.json'), encoding='utf-8') as f:
    man = json.load(f)
notes = []
for c in man['chapters']:
    num = c['number']
    notes.append(f'@ ulm/{num:02d}')
    notes.append(f"S {c['title']}: completări pentru examenul ULM, ce lipsește sau e greu de găsit în cursuri." if num else
                 'S Nota de surse a completărilor pentru examenul ULM: ce înseamnă [examen], [curs], [general].')
    for i, l in enumerate(c['leaves'], 1):
        with open(os.path.join(KB, 'ulm', c['dir'], l['file']), encoding='utf-8') as f:
            facts = re.findall(r'(?m)^- (.+)$', f.read()) or [
                'Completările ULM nu sunt un curs AR; [examen] = răspunsul oficial din chestionarul AR 2021, [curs X] = din '
                'curs, [general] = în afara cursului.']
        notes += [f'F {i:02d} {x}' for x in facts]
        notes.append(f"L {i:02d} {' · '.join(l['headings'])} || {KW.get(num, 'sursă, etichete')}")
sys.exit(subprocess.run([sys.executable, os.path.join(HERE, 'curate.py'), 'write'], input='\n'.join(notes).encode() + b'\n',
                        env={**os.environ, 'PYTHONUTF8': '1'}).returncode)
