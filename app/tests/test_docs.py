"""The developer documentation (AGENTS.md, docs/) matches the code."""
import glob
import os
import re

import pytest

from conftest import APP, REPO

ROOT = os.path.dirname(APP)
DOCS = sorted([os.path.join(ROOT, 'AGENTS.md'), os.path.join(ROOT, 'README.md'), os.path.join(APP, 'README.md'),
               *glob.glob(os.path.join(ROOT, 'docs', '**', '*.md'), recursive=True)])


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


SOURCES = [p for pat in ('*.py', '*.ps1', 'launcher/*.cs', 'web/*.js', 'web/*.html', 'web/*.css', 'tests/*.py') for p in glob.glob(os.path.join(APP, pat))]
CODE = '\n'.join(read(p) for p in SOURCES)


def links(path):
    return [m for m in re.findall(r'\]\(([^)]+)\)', read(path)) if not m.startswith(('http:', 'https:'))]


@pytest.mark.parametrize('path', DOCS, ids=lambda p: os.path.relpath(p, ROOT))
def test_links_and_size(path):
    for link in links(path):
        assert os.path.exists(os.path.join(os.path.dirname(path), link.split('#')[0])), link
    assert len(read(path).encode()) < 6000, 'split the page'


def test_every_page_is_reachable_from_the_root():
    seen, todo = set(), [os.path.join(ROOT, 'AGENTS.md')]
    while todo:
        p = os.path.normpath(todo.pop())
        if p not in seen and p.endswith('.md'):
            seen.add(p)
            todo += [os.path.join(os.path.dirname(p), x.split('#')[0]) for x in links(p)]
    top = {os.path.join(ROOT, 'README.md'), os.path.join(APP, 'README.md'), os.path.join(ROOT, 'docs', 'README.md')}
    assert {os.path.normpath(p) for p in DOCS} - seen <= {os.path.normpath(p) for p in top}


def test_code_map_is_complete():
    text = read(os.path.join(ROOT, 'docs', 'code-map.md'))
    for p in SOURCES:
        rel = os.path.relpath(p, APP).replace(os.sep, '/')
        if rel.startswith('tests/'):
            assert os.path.basename(rel) in read(os.path.join(ROOT, 'docs', 'testing', 'README.md')), rel
        else:
            assert f'`{rel}`' in text, rel
    for name in re.findall(r'`app/([\w/.-]+\.\w+)`', '\n'.join(map(read, DOCS))):
        assert os.path.exists(os.path.join(APP, name)), name


def test_every_endpoint_is_documented():
    text = read(os.path.join(ROOT, 'docs', 'backend', 'http-api.md'))
    code = {'chat', *re.findall(r'def api_(\w+)', read(os.path.join(APP, 'main.py')))}
    assert code == set(re.findall(r'(?m)^\| `(\w+)` \|', text))


@pytest.mark.parametrize('path', DOCS, ids=lambda p: os.path.relpath(p, ROOT))
def test_names_exist(path):
    """Functions, constants and element ids named in backquotes exist in the source."""
    for name in re.findall(r'`(#?[A-Za-z_][\w.-]*)(?:\([^`]*\))?`', read(path)):
        if name.startswith('#'):
            assert f'id="{name[1:]}"' in CODE, name
        elif re.fullmatch(r'[A-Z]\w+\.\w+|_?[a-z]+[A-Z]\w+|_[a-z]\w+|[A-Z_]{4,}', name):
            for part in name.split('.'):
                assert re.search(rf'\b{re.escape(part)}\b', CODE), name


def test_course_folder_is_separate():
    root = read(os.path.join(ROOT, 'AGENTS.md'))
    assert 'Ignore this file' in root[:300] and len(root.encode()) < 4500       # agents in cunostinte/ may load it too
    assert not [f for f in os.listdir(REPO) if f in ('app', 'docs', 'build', 'dist')]
    assert 'app/' not in read(os.path.join(REPO, 'AGENTS.md'))
