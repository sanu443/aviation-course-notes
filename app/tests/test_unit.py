"""Pure logic: CLI arguments, event reading, error texts, exam questions, pages, figures."""
import json
import os
import re

import pytest

from agent import Turn, activity, cli_command
from conftest import APP, REPO
from copilot_runtime import friendly
from knowledge import Knowledge, parse_questions


@pytest.fixture(scope='module')
def k():
    return Knowledge(REPO)


# ---- the wrapper adds nothing ----
@pytest.mark.parametrize('q', ['Ce e QNH?', '-minus', '/help', 'două\nrânduri', 'ghilimele "x" și \'y\'', 'ăîâșț', '--yolo', '@AGENTS.md'])
def test_question_reaches_cli_unchanged(q):
    cmd = cli_command('copilot.exe', q, 'sid')
    assert cmd[1] == '--prompt=' + q
    assert cmd[2:] == ['--session-id', 'sid', '--allow-tool', 'shell(python:*)', '--output-format', 'json', '--stream', 'on',
                       '--no-color', '--no-auto-update']


def test_model_only_when_chosen():
    assert '--model' not in cli_command('c', 'q', 's', 'auto')
    assert cli_command('c', 'q', 's', 'm1')[-2:] == ['--model', 'm1']


def test_no_extra_prompt_or_tools_in_source():
    with open(os.path.join(APP, 'agent.py'), encoding='utf-8') as f:
        src = f.read()
    for word in ('system_message', 'ADAPTER', '--available-tools', '--agent', '--no-custom-instructions', 'allow-all', 'yolo'):
        assert word not in src


# ---- reading the CLI's output ----
def turn(*events):
    seen = []
    t = Turn(seen.append)
    for e in events:
        t.feed(e if isinstance(e, str) else json.dumps(e))
    return t, seen


def msg(text, **kw):
    return {'type': 'assistant.message', 'data': {'content': text, **kw}}


def delta(text):
    return {'type': 'assistant.message_delta', 'data': {'deltaContent': text}}


def test_final_answer():
    t, seen = turn(delta('Sa'), delta('lut'), msg('Salut'), {'type': 'result', 'exitCode': 0})
    assert (t.answer, t.ended, t.exit) == ('Salut', True, 0)
    assert seen == [{'t': 'delta', 'v': 'Sa'}, {'t': 'delta', 'v': 'lut'}]


def test_text_before_tools_is_dropped():
    t, seen = turn(delta('Caut'), msg('Caut', toolRequests=[{}]), delta('Da'), msg('Da'))
    assert t.answer == 'Da' and {'t': 'sterge'} in seen


def test_answer_then_more_tools_then_answer():
    t, _ = turn(msg('Prima'), msg('', toolRequests=[{}]), msg('Ultima'))
    assert t.answer == 'Ultima'


def test_helper_agents_and_garbage_ignored():
    t, seen = turn({'type': 'assistant.message', 'agentId': 'x', 'data': {'content': 'intern'}}, 'nu e json', '[]', '{}', '"x"',
                   'null', '', '{"type": "assistant.message", "data": null}')
    assert t.answer == '' and seen == []


def test_partial_kept_when_stopped():
    assert turn(delta('par'), delta('țial'))[0].answer == 'parțial'


def test_error_kept():
    assert turn({'type': 'session.error', 'data': {'message': 'E'}})[0].error == 'E'


@pytest.mark.parametrize('cmd,expected', [
    ('python tools/kb.py ask "ce e QNH" "altimetru" -c met', 'Caut în cursuri: „ce e QNH”'),
    ('cd C:\\x; python tools/kb.py show met/10/02 -s QNH', 'Citesc pagina met/10/02'),
    ('python "tools/kb.py" toc', 'Răsfoiesc cuprinsul'),
    ("python tools/kb.py term 'givraj'", 'Caut definiția: „givraj”'),
    ('python tools\\kb.py figs "busola"', 'Caut imagini: „busola”'),
    ('Get-ChildItem', 'Consult materialele…')])
def test_activity(cmd, expected):
    assert activity('powershell', {'command': cmd}) == expected


def test_activity_odd_input():
    assert activity('view', {'path': 'C:\\a\\kb\\INDEX.md'}) == 'Citesc INDEX.md'
    assert activity(None, None) and activity('x', 'y') and activity('view', {})


@pytest.mark.parametrize('err,part', [
    ('Error: No authentication information found.', 'expirat'), ('Model "x" is not available.', 'Modelul ales'),
    ('Copilot CLI policy is off', 'Administratorul'), ('quota exceeded', 'Cota'), ('rate limit', 'Prea multe'),
    ('403 Forbidden', 'nu are acces'), ('error sending request', 'internetul'), ('timeout', 'internetul'),
    ('C:\\Users\\Administrator\\x failed', 'A apărut'), ('request id c401f', 'A apărut'), ('cannot generate, limit', 'A apărut')])
def test_friendly(err, part):
    assert part in friendly(Exception(err))


# ---- exam questions ----
def test_sources_and_categories(k):
    of, barza = k.quiz
    assert (of['nume'], barza['nume']) == ('Oficiale din 2021', 'Teste de la Aerodrom Barza')
    assert [c['nume'] for c in of['categorii']] == [
        'Legislație aeronautică', 'Cunoașterea aeronavei', 'Performanțe de zbor și planificarea zborului', 'Performanțe umane',
        'Meteorologie', 'Navigație', 'Proceduri operaționale', 'Principiile zborului', 'Comunicații']
    assert [len(c['intrebari']) for c in of['categorii']] == [25, 34, 15, 20, 15, 5, 25, 20, 11]
    assert [len(c['intrebari']) for c in barza['categorii']] == [57, 25, 25, 30, 21, 22, 22, 24, 71]


def test_barza_only_where_a_course_exists(k):
    assert all(c['curs'] in k.kb.SLUGS for c in k.quiz[1]['categorii'])
    assert 'Proceduri operaționale' in [c['nume'] for c in k.quiz[1]['categorii']]


def all_questions(k):
    return [(s['id'], q) for s in k.quiz for c in s['categorii'] for q in c['intrebari']]


def test_every_question_is_well_formed(k):
    for s, q in all_questions(k):
        where = f"{s} {q['nr']}"
        assert len(q['variante']) == 4 and 0 <= q['corect'] < 4, where
        assert q['text'] and all(q['variante']), where
        for x in [q['text'], q['detalii'], q['nota']] + q['variante']:
            assert not re.search(r'✔|\*\*|\$|răspuns corect$|cheia site-ului\)|\bJava\b|id site', x), (where, x)


def test_numbers_unique(k):
    for s in k.quiz:
        nr = [q['nr'] for c in s['categorii'] for q in c['intrebari']]
        assert len(nr) == len(set(nr))


def squash(t):
    return re.sub(r'[\W_]+', '', t).lower()


def test_official_key_matches_source(k):
    """Every question and its marked answer, compared with the original document by an independent reading."""
    with open(os.path.join(REPO, 'AR-Chestionare-ULM', 'AR-Chestionare-ULM.md'), encoding='utf-8') as f:
        src = f.read()
    n = 0
    for s, q in all_questions(k):
        if s == 'oficiale':
            block = re.split(r'\n#+ ', src.split(f"# {q['nr']}. ")[1])[0]
            want = re.search(r'- \*\*a\) (.*?)\*\*', block)[1]
            assert squash(q['variante'][q['corect']]) == squash(want), q['nr']
            n += 1
    assert n == 170


def test_barza_key_matches_source(k):
    with open(os.path.join(REPO, 'Chestionare-neoficiale-aerodrombarza', 'intrebari-noi.md'), encoding='utf-8') as f:
        src = f.read()
    for s, q in all_questions(k):
        if s == 'barza':
            block = src.split(f"### {q['nr']}. ")[1].split('\n### ')[0]
            want = re.search(r'(?m)^- [a-e]\) (.*?) ?✔', block)[1]
            assert squash(q['variante'][q['corect']]) == squash(want), q['nr']


def test_official_key_is_mixed_and_stable(k):
    pos = [q['corect'] for s, q in all_questions(k) if s == 'oficiale']
    assert min(pos.count(i) for i in range(4)) > 15
    assert Knowledge(REPO).quiz == k.quiz


def test_all_of_the_above_is_last(k):
    for _, q in all_questions(k):
        pinned = [bool(re.match('toate (variantele|răspunsurile)', v, re.I)) for v in q['variante']]
        assert pinned == sorted(pinned), q['nr']


def test_parser_small():
    q, = parse_questions('### N1.2. Text $60~km/h$\n\n*Neoficială · id site 5* · ⚠ cheie\n\n- a) unu;\n- b) Java\n'
                         '- c) doi ✔ (cheia site-ului)\n', '###')
    assert q['nr'] == 'N1.2' and q['text'] == 'Text 60 km/h' and q['nota'] == 'cheie' and sorted(q['variante']) == ['doi', 'unu;']
    assert q['variante'][q['corect']] == 'doi'


# ---- pages and figures ----
def test_every_page_opens(k):
    n = 0
    for slug in k.kb.SLUGS:
        for ch in k.kb.manifest(slug)['chapters']:
            num = re.match(r'(p\d-)?\d\d', ch['dir']).group(0)
            for i in range(1, len(ch['leaves']) + 1):
                p = k.page(f'{slug}/{num}/{i:02d}')
                assert p and p['titlu'] and p['curs'], (slug, num, i)
                n += 1
    assert n > 300


@pytest.mark.parametrize('addr', ['', 'met/99/01', 'met/10', '../x', 'met/10/99', 'xx/01/01', 'met/10/02/../../x'])
def test_bad_addresses(k, addr):
    assert not k.page(addr)


def test_every_figure_exists(k):
    assert len(k.figures) > 800
    assert not [f for f in k.figures.values() if not os.path.isfile(f['path'])]


def test_related_figures(k):
    r = k.related(['nav/p1-04/05'], 'erorile busolei la accelerare')
    assert r and all(x['id'] in k.figures for x in r) and len(r) <= 6
    assert k.related(['met/99/99', 'x'], 'x') == [] and k.related([], '') == []
