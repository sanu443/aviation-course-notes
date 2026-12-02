"""Retrieval check: Romanian questions -> where the answer lives. Run after changing kb.py or curating chapters.

    python tools/eval.py        # prints misses, hit@1 / hit@3 / hit@6 and average output size of `ask`
"""
import contextlib
import io
import os
import re
import sys
from types import SimpleNamespace

import kb

# (question, accepted address prefixes: chapter or leaf)
CASES = [
    ('ce este QNH?', ['met/02/01', 'met/10']),
    ('care este diferența dintre QNH și QFE', ['met/02', 'met/10']),
    ('ce valori are atmosfera standard la nivelul mării', ['met/01/02', 'pu/01']),
    ('cum se calculeaza baza norilor', ['met/05/02']),
    ('care sunt norii frontului cald', ['met/06/03']),
    ('ce este gradientul adiabatic uscat', ['met/03']),
    ('cum se formează ceața de radiație', ['met/05/06', 'ppz/03/19']),
    ('ce înseamnă CAVOK', ['met/11', 'ppz/03']),
    ('decodifică un METAR', ['met/11', 'ppz/03']),
    ('legea lui Buys Ballot', ['met/04/03']),
    ('ce este vântul catabatic', ['met/04']),
    ('stadiile norului cumulonimbus', ['met/08']),
    ('ce este givrajul sticlos (poleiul)', ['met/07', 'ppz/03']),
    ('care este viteza VNE la Savannah', ['savannah']),
    ('viteza de angajare Savannah cu flaps', ['savannah/03', 'savannah/05']),
    ('pană de motor după decolare Savannah', ['savannah/06']),
    ('capacitate rezervoare combustibil Savannah', ['savannah/02', 'savannah/04']),
    ('ce viteză de planare are Savannah', ['savannah/05', 'savannah/06']),
    ('vânt lateral maxim Savannah', ['savannah/03']),
    ('consum combustibil Savannah', ['savannah/05']),
    ('cum ies din vrie cu Savannah', ['savannah/06']),
    ('limitele de centraj la Savannah', ['savannah/04', 'savannah/03']),
    ('ce este giroorizontul', ['cga/11']),
    ('cum funcționează altimetrul', ['cga/09']),
    ('rolul magnetourilor la motor', ['cga/06']),
    ('cum funcționează carburatorul', ['cga/06/10', 'cga/06/11']),
    ('ce este o elice cu pas variabil', ['cga/07', 'pz/06']),
    ('cum se transmite un mesaj de pericol MAYDAY', ['com/03', 'la/p1-11', 'ppz/03']),
    ('ce înseamnă codul transponder 7600', ['com', 'nav/p2-06']),
    ('alfabetul fonetic', ['com/02']),
    ('pierderea comunicatiei radio', ['com/03', 'la/p1-05']),
    ('semnale de interceptare', ['com/03', 'la/p1-05']),
    ('vârsta minimă pentru licența de pilot', ['la/p1-03', 'la/p2-02']),
    ('clase de spațiu aerian', ['la/p1-08', 'com', 'la/p1-05', 'nav/p1-06']),
    ('reguli de prioritate între aeronave', ['la/p1-05']),
    ('lumini de navigație ale aeronavei', ['la/p1-05', 'cga/08']),
    ('minime VFR vizibilitate și distanță față de nori', ['la/p1-05', 'la/p1-08']),
    ('marcaje de pistă', ['la/p1-10']),
    ('ce este declinația magnetică', ['nav/p1-04']),
    ('deviația compasului', ['nav/p1-04', 'cga/10']),
    ('ce este o ortodromă și o loxodromă', ['nav/p1-01', 'nav/p1-05']),
    ('cum se calculează triunghiul vântului', ['nav/p1-08', 'nav/p1-09', 'nav/p1-10']),
    ('regula 1 la 60', ['nav/p2-04/05', 'nav/p1-10', 'nav/p1-08']),
    ('cum funcționează VOR', ['nav/p2-04', 'cga/13']),
    ('ce este NDB și ADF', ['nav/p2-03', 'cga/13']),
    ('câți sateliți sunt necesari pentru GPS', ['nav/p2-07']),
    ('conversie oră locală în UTC', ['nav/p1-02']),
    ('simptomele hipoxiei', ['pu/03', 'pu/04']),
    ('ce este hiperventilația', ['pu/03', 'pu/04']),
    ('vederea nocturnă adaptarea la întuneric', ['pu/05']),
    ('efectul alcoolului asupra pilotului', ['pu/08']),
    ('atitudini periculoase ale pilotului', ['pu/09']),
    ('boala de decompresie după scufundări', ['pu/03']),
    ('memoria pe termen scurt', ['pu/09']),
    ('formula portanței', ['pz/03', 'pz/02', 'pz/01']),
    ('rezistența indusă', ['pz/04']),
    ('ce este unghiul de atac critic', ['pz/13', 'pz/03']),
    ('factorul de sarcină în viraj', ['pz/12', 'pz/13']),
    ('efectul invers al eleroanelor', ['pz/08']),
    ('ce este centrajul și CMA', ['pz/07', 'ppz/01']),
    ('stabilitate longitudinală', ['pz/07']),
    ('cum influențează altitudinea densimetrică decolarea', ['ppz/02', 'cga/06']),
    ('distanța de aterizare factori', ['ppz/02']),
    ('rezervă de combustibil la planificarea zborului', ['ppz/03', 'ppz/02']),
    ('cum se completează planul de zbor OACI', ['ppz/03', 'nav/p1-10']),
    ('ce este un NOTAM', ['ppz/03', 'la/p1-09']),
    ('moment braț greutate centraj calcul', ['ppz/01']),
]


def beginner():
    """Everyday wordings (eval_beginner.txt: question|accepted addresses): does `ask` mention the right page at all?"""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'eval_beginner.txt')
    with open(path, encoding='utf-8') as f:
        cases = [l.strip().rsplit('|', 1) for l in f if '|' in l]
    hit = 0
    for q, ok in cases:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            kb.cmd_ask(SimpleNamespace(query=q, course=None, budget=3500, n=6))
        got = re.findall(r'\b[a-z]+/(?:p\d-)?\d\d/\d\d', buf.getvalue())
        good = any(g == o or g.startswith(o) for g in got for o in ok.split())
        hit += good
        if not good:
            print(f'beginner miss {q!r} got {list(dict.fromkeys(got))[:4]}')
    print(f'beginner={hit}/{len(cases)}')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    data = kb.load()
    hit = {1: 0, 3: 0, 6: 0}
    size = 0
    for q, ok in CASES:
        order = []
        for i, _ in kb.search(data, q):
            a = data['units'][i]['addr']
            if a not in order:
                order.append(a)
            if len(order) >= 6:
                break
        rank = next((k for k, a in enumerate(order, 1) if any(a == o or a.startswith(o + '/') for o in ok)), None)
        for k in hit:
            hit[k] += bool(rank and rank <= k)
        if not rank or rank > 1:
            print(f'rank={rank} {q!r} got {order[:3]}')
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            kb.cmd_ask(SimpleNamespace(query=q, course=None, budget=3500, n=6))
        size += len(buf.getvalue())
    beginner()
    n = len(CASES)
    print(' '.join(f'hit@{k}={v / n:.0%}' for k, v in hit.items()), f'n={n} ask={size // n} chars')


if __name__ == '__main__':
    main()
