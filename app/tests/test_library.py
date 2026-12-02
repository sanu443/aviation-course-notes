"""The Cursuri tab (library.py) and the figures beside the paragraphs of an answer."""
import json
import os
import re
import subprocess
import sys

import pytest

import main
from conftest import REPO
from knowledge import ADDR, Knowledge
from library import Library, flat
from test_server import api


@pytest.fixture(scope='module')
def k():
    return Knowledge(REPO)


@pytest.fixture
def lib(k, tmp_path):
    return Library(k, str(tmp_path / 'cursuri.json'), main.load_json, main.save_json)


MARK = {'adresa': 'met/10/02', 'inceput': 10, 'sfarsit': 30, 'text': 'douăzeci de semne', 'culoare': 'verde', 'nota': 'de reținut'}


def test_contents(lib, k):
    assert [c['id'] for c in lib.courses] == [s for s in k.kb.SLUGS if s not in ('chest', 'ulm')]
    for a in lib.addresses:
        assert ADDR.fullmatch(a) and k.page(a)['text'], a
    nav = next(c for c in lib.courses if c['id'] == 'nav')
    assert {c['parte'] for c in nav['capitole'] if not c['intro']} == {1, 2}
    assert all(c['parte'] == 0 for c in lib.courses[0]['capitole'])
    assert not [c['titlu'] for x in lib.courses for c in x['capitole'] if 'Front matter' in c['titlu']]


def test_place_is_kept(lib, k):
    assert lib.state()['ultim'] is None
    lib.update({'pagina': 'met/10/02', 'pozitie': 3.25})
    lib.update({'pagina': 'nav/p1-04/05', 'pozitie': 1})
    again = Library(k, lib.path, main.load_json, main.save_json).state()
    assert again['ultim'] == 'nav' and again['cursuri']['met'] == {'pagina': 'met/10/02', 'pozitie': 3.25, 'citite': []}
    lib.update({'pagina': 'met/99/99', 'pozitie': 7})
    lib.update({'pagina': 'chest/01/01'})
    assert lib.state() == again


def test_read_bookmarks_size(lib):
    for _ in range(2):
        lib.update({'citita': {'adresa': 'met/10/01', 'da': True}, 'semn': {'adresa': 'met/10/02', 'da': True}, 'marime': 20})
    s = lib.state()
    assert (s['cursuri']['met']['citite'], s['semne'], s['marime']) == (['met/10/01'], ['met/10/02'], 20)
    lib.update({'citita': {'adresa': 'met/10/01', 'da': False}, 'semn': {'adresa': 'met/10/02', 'da': False}, 'marime': 500})
    s = lib.state()
    assert (s['cursuri']['met']['citite'], s['semne'], s['marime']) == ([], [], 20)
    for bad in ({'citita': 1}, {'semn': {'adresa': []}}, {'pagina': {}}, {'marime': None}):
        lib.update(bad)
    assert lib.state() == s


def test_highlights(lib):
    m = lib.put_mark(MARK)
    assert re.fullmatch('[0-9a-f]{32}', m['id']) and {x: m[x] for x in MARK} == MARK
    m2 = lib.put_mark({**m, 'culoare': 'roz', 'nota': ''})
    assert lib.state()['insemnari'] == [m2] and m2['id'] == m['id'] and m2['culoare'] == 'roz'
    other = lib.put_mark({**MARK, 'culoare': 'negru'})
    assert other['culoare'] == 'galben' and len(lib.state()['insemnari']) == 2
    lib.drop_mark(m['id'])
    assert [x['id'] for x in lib.state()['insemnari']] == [other['id']]
    for bad in ({}, {**MARK, 'adresa': 'x'}, {**MARK, 'sfarsit': 5}, {**MARK, 'inceput': '1'}, {**MARK, 'inceput': True}):
        assert lib.put_mark(bad) == {}


@pytest.mark.parametrize('text', ['{stricat', '[]', '{"cursuri": [], "semne": 5, "insemnari": {"a": 1}, "marime": "x", "ultim": []}',
                                  '{"cursuri": {"met": {"pagina": [], "pozitie": "x", "citite": [1, {}]}}, "insemnari": [1, {}]}'])
def test_damaged_file(lib, text):
    with open(lib.path, 'w') as f:
        f.write(text)
    assert lib.state()['marime'] == 17
    lib.update({'pagina': 'met/10/02'})
    assert lib.state()['ultim'] == 'met'


def test_search(lib):
    r = lib.search('calaj ALTIMETRIC')
    assert r[0]['adresa'] == 'met/10/02' and 'alaj' in r[0]['fragment']
    assert lib.search('presiune', 'met') and all(x['adresa'].startswith('met/') for x in lib.search('presiune', 'met'))
    assert [x['adresa'] for x in lib.search('înălțime')] == [x['adresa'] for x in lib.search('inaltime')]
    assert lib.search('xyzxyz') == lib.search(' ') == lib.search('a') == []
    for s in ('ÎnĂLȚime ½ ﬁ İ', '°C Δp'):
        assert len(flat(s)) == len(s)


def test_over_http(server):
    r = api(server, 'cursuri')
    assert len(r['cursuri']) == 10 and r['stare']['insemnari'] == []
    api(server, 'curs_stare', pagina='met/10/02', pozitie=2.5)
    m = api(server, 'insemnare', **MARK)
    s = api(server, 'cursuri')['stare']
    assert s['ultim'] == 'met' and s['cursuri']['met']['pozitie'] == 2.5 and s['insemnari'] == [m]
    api(server, 'insemnare_stergere', id=m['id'])
    assert api(server, 'cursuri')['stare']['insemnari'] == []
    assert api(server, 'curs_cauta', text='givraj', curs='met') and api(server, 'curs_cauta') == []


# ---- figures of the paragraphs used in an answer ----
def kb(*args):
    r = subprocess.run([sys.executable, 'tools/kb.py', *args], cwd=REPO, capture_output=True)
    assert r.returncode == 0, r.stderr
    return r.stdout.decode()


LINE = re.compile(r'!\[[^\]\n]*\]\(<([^<>\n]+_img\.jpg)>\)')


@pytest.mark.parametrize('args,figure', [
    (['ask', 'ce e calajul altimetric QNH QFE'], '57134800'), (['ask', 'erorile busolei la accelerare'], '0f26e701'),
    (['show', 'met/10/02'], '57134800'), (['figs', 'Erorile busolei'], '0f26e701')])
def test_course_search_gives_figures(args, figure):
    paths = LINE.findall(kb(*args))
    assert any(os.path.basename(p).startswith(figure) for p in paths)
    assert all(os.path.isfile(os.path.join(REPO, p)) for p in paths) and '⟦' not in kb(*args)


def test_every_figure_line_is_valid_and_complete(k):
    n = 0
    for slug in k.kb.SLUGS:
        for ch in k.kb.manifest(slug)['chapters']:
            num = re.match(r'(p\d-)?\d\d', ch['dir']).group(0)
            for i in range(1, len(ch['leaves']) + 1):
                for f in k.kb.leaf_figures(f'{slug}/{num}/{i:02d}')[1]:
                    m = LINE.fullmatch(k.kb.fig_md(f))
                    assert m and os.path.isfile(os.path.join(REPO, m[1])), f
                    n += 1
    assert n >= len(k.figures)


def test_caption_belongs_to_its_figure(k):
    caps = {f['path'][-40:-32]: f['caption'] for f in k.kb.leaf_figures('nav/p1-04/05')[1]}
    assert list(caps.values())[0].startswith('Fig.4.18') and list(caps.values())[1].startswith('Fig.4.19')


@pytest.mark.parametrize('addr,answer,figure', [
    ('met/10/02', 'Înainte de decolare se aduce altimetrul la 0 cu presiunea QFE a pragului pistei; apoi se face calajul altimetric.', '57134800'),
    ('nav/p1-04/05', 'Pe cap estic, la accelerare busola arată un viraj spre nord, iar la decelerare spre sud: sunt erorile busolei.', '7fe5741e'),
    ('pu/06/01', 'Urechea are trei părți: externă, medie și internă.', 'c1278da9')])
def test_figure_beside_the_paragraph(k, addr, answer, figure):
    first = k.related([addr], answer)[0]
    assert first['id'] == figure and first['paragraf'] and first['legenda']


def test_unrelated_answer_has_no_figure_of_its_own(k):
    assert not any(x['paragraf'] for x in k.related(['met/10/02'], 'Nu știu să răspund la întrebarea despre licențe și vârstă.'))


def test_instructions_ask_for_figures():
    with open(os.path.join(REPO, 'AGENTS.md'), encoding='utf-8') as f:
        assert '## Figuri' in f.read()
