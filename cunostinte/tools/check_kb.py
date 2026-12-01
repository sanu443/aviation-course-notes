"""Checks that every course is in the knowledge base and follows the same progressive disclosure:
AGENTS.md -> INDEX.md -> kb/<course>/INDEX.md -> kb/<course>/<chapter>/INDEX.md -> leaf.

Usage:  python tools/check_kb.py [course ...]      exit code 1 if anything is wrong
Needs no model. Per course: source text present in the leaves, each level links to the next, sizes, facts, search.
"""
import os
import re
import subprocess
import sys
import unicodedata
from collections import Counter
from urllib.parse import unquote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kb  # noqa: E402
from build_indexes import load_all  # noqa: E402
from build_kb import COURSES  # noqa: E402

ROOT, KB = kb.ROOT, kb.KB
MAX_LEAF, MAX_CHAPTER, MAX_COURSE = 17_000, 17_000, 12_000     # bytes opened at each level
problems = []


def problem(where, what):
    problems.append(f'{where}: {what}')


def read(*p):
    with open(os.path.join(*p), encoding='utf-8') as f:
        return f.read()


def words(text):
    """Words as the source writes them: no links, image targets, markup or diacritics."""
    text = re.sub(r'!\[[^\]]*\]\([^)]*\)|<img[^>]*>|\]\([^)]*\)', ' ', text)
    text = unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode().lower()
    return re.findall(r'[a-z0-9]+', text)


def missing_text(source, leaves):
    """Source lines whose words are in no leaf (blank-page notes aside)."""
    have = set()
    for t in leaves:
        w = words(t)
        have.update(zip(w, w[1:], w[2:], w[3:]))
    out = []
    for i, line in enumerate(source.split('\n'), 1):
        w = words(line)
        if len(w) >= 6 and not re.search(r'(?i)SPA[ȚŢT]IU\s+L[ĂA]SAT\s+LIBER', line):
            grams = list(zip(w, w[1:], w[2:], w[3:]))
            if sum(g in have for g in grams) < 0.8 * len(grams):
                out.append((i, line.strip()[:90]))
    return out


def run(*args):
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'kb.py'), *args], cwd=ROOT, capture_output=True)
    return r.returncode, r.stdout.decode('utf-8', 'replace')


def check_folders():
    known = {kb.manifest(s)['source'].replace('\\', '/').split('/')[0] for s in kb.SLUGS}
    for d in sorted(os.listdir(ROOT)):
        if os.path.isdir(os.path.join(ROOT, d)) and (d.startswith('AR-') or d == 'Savannah') and d not in known:
            problem(d, 'course folder not in the knowledge base')
    for slug, prefix, *_ in COURSES:
        if slug not in kb.SLUGS:
            problem(slug, f'no knowledge base for {prefix}')
    agents, index, toc = read(ROOT, 'AGENTS.md'), read(ROOT, 'INDEX.md'), run('toc')[1]
    questions = read(KB, 'INTREBARI.md')
    for s in kb.SLUGS:
        if f'`{s}`' not in agents:
            problem(s, 'not listed in AGENTS.md')
        if f'(kb/{s}/INDEX.md)' not in index:
            problem(s, 'not linked from INDEX.md')
        if not re.search(rf'(?m)^{s}\s', toc):
            problem(s, 'not in `kb.py toc`')
        if s != 'chest' and not re.search(rf'(?m)^- {s}/', questions):
            problem(s, 'no beginner questions in INTREBARI.md')


def check_course(slug, d):
    man, chapters = d['manifest'], d['chapters']
    course = read(KB, slug, 'INDEX.md')
    if len(course.encode()) > MAX_COURSE:
        problem(slug, f'course index of {len(course.encode())} bytes')
    leaves, n_facts, found, asked = [], 0, 0, 0
    for c in chapters:
        where, num = f'{slug}/{c["dir"]}', re.match(r'(p\d-)?\d\d', c['dir']).group(0)
        text = read(KB, slug, c['dir'], 'INDEX.md')
        content = bool(c['number']) and 'bibliografie' not in c['dir']
        if f']({c["dir"]}/INDEX.md)' not in course:
            problem(where, 'not linked from the course index')
        if '](../INDEX.md)' not in text:
            problem(where, 'no way back to the course index')
        if len(text.encode()) > MAX_CHAPTER:
            problem(where, f'chapter index of {len(text.encode())} bytes')
        if c['auto'] or c['todo'] or not c['summary']:
            problem(where, 'not curated')
        on_disk = {f for f in os.listdir(os.path.join(KB, slug, c['dir'])) if f.endswith('.md') and f != 'INDEX.md'}
        if on_disk != {leaf['file'] for leaf in c['leaves']}:
            problem(where, 'files on disk differ from the manifest')
        fact_of = Counter(unquote(x) for f in c['facts'] for x in re.findall(r'\]\(([^)]+)\)', f))
        n_facts += len(c['facts'])
        for n, leaf in enumerate(c['leaves'], 1):
            addr, body = f'{slug}/{num}/{n:02d}', read(KB, slug, c['dir'], leaf['file'])
            leaves.append(body)
            if len(body.encode()) > MAX_LEAF and slug != 'chest':
                problem(addr, f'leaf of {len(body.encode())} bytes')
            if not body.startswith('🧭') or '](INDEX.md)' not in body[:600]:
                problem(addr, 'no breadcrumb to the chapter index')
            if not os.path.samefile(kb.leaf_path(addr), os.path.join(KB, slug, c['dir'], leaf['file'])):
                problem(addr, 'address opens another file')
            row = next((r for r in c['rows'] if unquote(r['file']) == leaf['file']), None)
            if not row:
                problem(addr, 'not in the chapter table')
            if content and not fact_of[leaf['file']]:
                problem(addr, 'no fact points to it')
            if row and content and slug != 'chest':
                asked += 1
                found += addr in run('find', row['covers'], '-c', slug, '-n', '6')[1]
        for cmd in (['toc', f'{slug}/{num}'], ['facts', f'{slug}/{num}'], ['show', f'{slug}/{num}/01']):
            if run(*cmd)[0]:
                problem(slug, 'kb.py fails: ' + ' '.join(cmd))
    if run('toc', slug)[0]:
        problem(slug, 'kb.py fails: toc ' + slug)
    for i, line in missing_text(read(ROOT, man['source']), leaves):
        problem(f'{slug} source line {i}', f'in no leaf: {line}')
    if found < 0.9 * asked:
        problem(slug, f'search finds only {found}/{asked} pages by their own description')
    size = sum(len(x.encode()) for x in leaves)
    print(f'{slug:9} {len(chapters):3} chapters {len(leaves):3} leaves {size // 1024:4} KB {n_facts:4} facts '
          f'({size // max(n_facts, 1):5} bytes/fact)  search {found}/{asked}', flush=True)


def main():
    check_folders()
    data = load_all()
    for slug in sys.argv[1:] or kb.SLUGS:
        check_course(slug, data[slug])
    for p in problems:
        print('PROBLEM', p)
    print(f'{len(problems)} problems')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
