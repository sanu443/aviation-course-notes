"""Phase 2: aggregate curated chapter INDEX.md files into course indexes, root INDEX.md and the glossary,
then validate the whole knowledge base (format, TODOs, links).

Usage:  python tools/build_indexes.py            # build + validate
        python tools/build_indexes.py --check    # validate only
"""
import json
import os
import re
import sys
import unicodedata
from collections import defaultdict
from urllib.parse import unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KB = os.path.join(ROOT, 'kb')
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_kb import COURSES  # noqa: E402
COURSES = [c for c in COURSES if os.path.exists(os.path.join(KB, c[0], '_manifest.json'))]
from course_info import COURSE_BLURBS, TOPIC_ROUTER  # noqa: E402

TERM_RE = re.compile(r'^- \*\*(?P<term>.+?)\*\*\s*\((?P<paren>[^)]*(?:\([^)]*\)[^)]*)*)\)\s*—\s*(?P<defn>.+?)\s*→\s*'
                     r'\[(?P<label>[^\]]+)\]\((?P<link>[^)]+)\)\s*$')
ROW_RE = re.compile(r'^\|\s*\[(?P<file>[^\]]+)\]\([^)]+\)\s*\|(?P<covers>[^|]*)\|(?P<kw>[^|]*)\|(?P<fig>[^|]*)\|\s*$')


def fold(s):
    s = unicodedata.normalize('NFKD', re.sub(r'[*_`"„”(]', '', s)).encode('ascii', 'ignore').decode().lower()
    return s.strip()


def section(text, name):
    m = re.search(rf'^## {re.escape(name)}\s*$(.*?)(?=^## |\Z)', text, re.M | re.S)
    return m.group(1).strip() if m else ''


def read_index(base):
    """A chapter INDEX.md with all its facts: long chapters keep them in fapte/NN.md, one file per leaf."""
    with open(os.path.join(base, 'INDEX.md'), encoding='utf-8') as f:
        text = f.read()

    def facts(m):
        with open(os.path.join(base, m[1]), encoding='utf-8') as f:
            return '\n'.join(l.replace('](../', '](') for l in f.read().splitlines() if l.startswith('- '))
    return re.sub(r'(?m)^\* \[fapte/\d\d\]\((fapte/\d\d\.md)\).*$', facts, text)


def parse_chapter(slug, cdir_name, path):
    text = read_index(os.path.dirname(path))
    title = re.search(r'^# (.+)$', text, re.M).group(1).strip()
    sm = re.search(r'^\*\*Summary:\*\*\s*(.+)$', text, re.M)
    facts = [l for l in section(text, 'Key facts').splitlines() if l.startswith('- ')]
    rows = [ROW_RE.match(l) for l in section(text, 'Leaves').splitlines() if l.startswith('| [')]
    terms, bad_terms = [], []
    for l in section(text, 'Terms').splitlines():
        if not l.startswith('- '):
            continue
        m = TERM_RE.match(l.strip())
        (terms if m else bad_terms).append(m.groupdict() if m else l)
    return {'slug': slug, 'dir': cdir_name, 'title': title, 'summary': sm.group(1).strip() if sm else '',
            'facts': facts, 'rows': [r.groupdict() for r in rows if r], 'terms': terms,
            'bad_terms': bad_terms, 'todo': 'TODO' in text, 'notes': 'curator-notes' in text, 'auto': '<!-- auto -->' in text}


MAX_INDEX = 17_000      # bytes: an index is never longer to read than a page of the course


def split_facts(slug, c):
    """Long chapter index: move its facts to fapte/NN.md (one file per leaf) and leave a pointer per file."""
    base = os.path.join(KB, slug, c['dir'])
    path, fdir = os.path.join(base, 'INDEX.md'), os.path.join(base, 'fapte')
    text = read_index(base)
    if os.path.isdir(fdir):
        for f in os.listdir(fdir):
            os.remove(os.path.join(fdir, f))
        os.rmdir(fdir)
    if len(text.encode()) <= MAX_INDEX:
        write(path, text)
        return
    groups = defaultdict(list)
    for l in section(text, 'Key facts').splitlines():
        if l.startswith('- '):
            groups[re.search(r'\[(\d\d)\]\(', l.rpartition('→')[2])[1]].append(l)
    os.makedirs(fdir)
    crumb = re.match(r'🧭 Path: (.*)', text)[1].replace('](../', '](../../')
    crumb, _, title = crumb.rpartition(' › ')
    pointers = []
    for n in sorted(groups):
        leaf = next(x for x in c['leaves'] if x['file'].startswith(n + '-'))
        body = [re.sub(r'\[(\d\d)\]\(', r'[\1](../', l) for l in groups[n]]
        write(os.path.join(fdir, n + '.md'), '\n'.join(
            [f'🧭 Path: {crumb} › [{title}](../INDEX.md) › Fapte {n}', '',
             f'# Fapte: {leaf["title"]}', '', f'Textul integral: [{leaf["file"]}](../{leaf["file"]})', ''] + body))
        pointers.append(f'* [fapte/{n}](fapte/{n}.md) · {len(groups[n])} fapte')
    note = 'Faptele sunt pe fișiere; alege după tabelul de mai jos și deschide doar unul.'
    new = f'## Key facts\n\n{note}\n\n' + '\n'.join(pointers) + '\n\n'
    text = re.sub(r'(?ms)^## Key facts\s*$.*?(?=^## )', lambda m: new, text)
    write(path, text)


def load_all():
    data = {}
    for slug, *_ in COURSES:
        man = json.load(open(os.path.join(KB, slug, '_manifest.json'), encoding='utf-8'))
        chs = []
        for c in man['chapters']:
            ch = parse_chapter(slug, c['dir'], os.path.join(KB, slug, c['dir'], 'INDEX.md'))
            ch['leaves'] = c['leaves']
            ch['number'] = c['number']
            ch['part'] = c['part']
            chs.append(ch)
        data[slug] = {'manifest': man, 'chapters': chs}
    return data


def short(s, n=260):
    s = s.replace('|', '/')
    return s if len(s) <= n else s[:n].rsplit(' ', 1)[0] + ' …'


def write(path, content):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(content.rstrip() + '\n')


def chapter_addr(slug, c):
    return f"{slug}/{re.match(r'(p[0-9]-)?[0-9][0-9]', c['dir']).group(0)}"


def build_course_index(slug, d):
    man, chs = d['manifest'], d['chapters']
    ro, en = man['title_ro'], man['title_en']
    lines = [f'🧭 Path: [KB](../../INDEX.md) › {ro}', '',
             f'# {ro} — {en}', '',
             f'> Sursă: `{man["source"]}` · {len(chs)} capitole · {sum(len(c["leaves"]) for c in chs)} fișiere · '
             f'[Figuri](FIGURES.md)', '',
             COURSE_BLURBS.get(slug, ''), '',
             'Alege capitolul și deschide-i `INDEX.md`; deschide un fișier (leaf) doar dacă indexul nu e suficient. '
             'Scurtătură: `python tools/kb.py facts <adresă>`.', '',
             '| Adresă | Capitol | Conținut | Fișiere |', '|---|---|---|---|']
    for c in chs:
        lines.append(f'| `{chapter_addr(slug, c)}` | [{c["title"]}]({c["dir"]}/INDEX.md) | '
                     f'{short(c["summary"], 330)} | {len(c["leaves"])} |')
    write(os.path.join(KB, slug, 'INDEX.md'), '\n'.join(lines))


def build_root(data):
    n_leaves = sum(len(c['leaves']) for d in data.values() for c in d['chapters'])
    n_terms = sum(len(c['terms']) for d in data.values() for c in d['chapters'])
    lines = ['# Bază de cunoștințe — curs de pilot (PPL) și manual ICP Savannah', '',
             f'{len(data)} cursuri, {n_leaves} fișiere mici, {n_terms} termeni. Regulile de utilizare sunt în '
             '[AGENTS.md](AGENTS.md). Cea mai rapidă cale: `python tools/kb.py ask "întrebarea"`.', '',
             '## Cursuri', '', '| Cod | Curs | Subiecte |', '|---|---|---|']
    for slug, *_ in COURSES:
        lines.append(f'| `{slug}` | [{data[slug]["manifest"]["title_ro"]}](kb/{slug}/INDEX.md) | '
                     f'{COURSE_BLURBS.get(slug, "")} |')
    lines += ['', '## Unde caut? (subiecte din mai multe cursuri)', '', '| Subiect | Mergi la |', '|---|---|']
    for topic, targets in TOPIC_ROUTER:
        lines.append(f'| {topic} | ' + ' · '.join(f'[{label}](kb/{p}/INDEX.md)' for label, p in targets) + ' |')
    lines += ['', '## Alte intrări', '',
              '- [Glosar A–Z](kb/GLOSSARY.md) · [Listă de căutare fără diacritice](kb/CAUTARE.md) (numai cu grep) · '
              'figuri: `kb/<curs>/FIGURES.md`',
              '- Întreținere: [tools/README.md](tools/README.md)']
    write(os.path.join(ROOT, 'INDEX.md'), '\n'.join(lines))


def plain(s):
    s = s.replace('ț', 't').replace('ţ', 't').replace('ș', 's').replace('ş', 's')
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()


def build_search_list(data):
    """One diacritics-free line per leaf, for agents that can only grep."""
    lines = ['# Lista de cautare (o linie per fisier, fara diacritice)', '',
             'Nu citi fisierul integral: foloseste grep, de ex. `grep -i "givraj" kb/CAUTARE.md`.', '']
    for slug, d in data.items():
        for c in d['chapters']:
            if not c['number']:
                continue
            kw = {unquote(r['file']): r for r in c['rows']}
            for l in c['leaves']:
                r = kw.get(l['file'], {'kw': '', 'covers': ''})
                words = dict.fromkeys(w.strip() for w in (plain(' · '.join(l['headings'][:12]) + ' · ' + r['kw'])
                                                          .replace(',', ' · ').split(' · ')) if len(w.strip()) > 1)
                lines.append(f"kb/{slug}/{c['dir']}/{l['file']} :: {plain(c['title'])} :: {', '.join(words)[:420]}")
    write(os.path.join(KB, 'CAUTARE.md'), '\n'.join(lines))


def build_glossary(data):
    gdir = os.path.join(KB, 'glossary')
    os.makedirs(gdir, exist_ok=True)
    for f in os.listdir(gdir):
        os.remove(os.path.join(gdir, f))
    buckets = defaultdict(list)
    for slug, d in data.items():
        for c in d['chapters']:
            for t in c['terms']:
                key = fold(t['term'])
                letter = key[:1].upper() if key[:1].isalpha() else '0-9'
                link = f'../{slug}/{c["dir"]}/{t["link"]}'
                buckets[letter].append((key, f'- **{t["term"]}** ({t["paren"]}) — {t["defn"]} '.replace(' (EN: n/a)', '') +
                                             f'→ [{slug} › {c["dir"][:24]}]({link})'))
    idx = ['🧭 Path: [KB](../INDEX.md) › Glosar', '', '# Glosar (A–Z)', '',
           'Câte un rând per termen: **termen** (EN: echivalent; abreviere) — definiție → fișierul sursă. '
           'Același termen poate apărea o dată per curs.', '',
           'Rapid: `python tools/kb.py term "termen"` sau `grep -i "termen" kb/glossary/*.md`.', '',
           '| Litera | Termeni |', '|---|---|']
    for letter in sorted(buckets):
        entries = sorted(buckets[letter])
        body = [f'🧭 Path: [KB](../../INDEX.md) › [Glosar](../GLOSSARY.md) › {letter}', '',
                f'# Glosar — {letter}', ''] + [e for _, e in entries]
        write(os.path.join(gdir, f'{letter}.md'), '\n'.join(body))
        idx.append(f'| [{letter}](glossary/{letter}.md) | {len(entries)} |')
    write(os.path.join(KB, 'GLOSSARY.md'), '\n'.join(idx))


def check_links():
    bad = []
    for base, _, files in os.walk(ROOT):
        if '.git' in base or 'tools' in base.split(os.sep)[-1:]:
            continue
        for f in files:
            if not f.endswith('.md') or base == ROOT and f != 'INDEX.md' and f != 'AGENTS.md':
                continue
            if not base.startswith(KB) and base != ROOT:
                continue
            p = os.path.join(base, f)
            for m in re.finditer(r'\]\(([^)\s]+)\)|src="([^"]+)"', open(p, encoding='utf-8').read()):
                link = m.group(1) or m.group(2)
                if link.startswith(('http', '#', 'mailto:')):
                    continue
                tgt = os.path.normpath(os.path.join(base, unquote(link.split('#')[0])))
                if not os.path.exists(tgt):
                    bad.append((os.path.relpath(p, ROOT), link))
    return bad


def validate(data):
    problems = []
    for slug, d in data.items():
        for c in d['chapters']:
            where = f'{slug}/{c["dir"]}'
            if c['todo']:
                problems.append(f'{where}: TODO left')
            if c['notes']:
                problems.append(f'{where}: curator-notes block left')
            if not c['summary'] or c['summary'] == 'TODO':
                problems.append(f'{where}: missing summary')
            if len(c['rows']) != len(c['leaves']):
                problems.append(f'{where}: leaf table has {len(c["rows"])} parsable rows, expected {len(c["leaves"])}')
            for r in c['rows']:
                if not r['covers'].strip() or not r['kw'].strip():
                    problems.append(f'{where}: empty cell for {r["file"]}')
            for b in c['bad_terms']:
                problems.append(f'{where}: bad term line: {b[:90]}')
            for t in c['terms']:
                if not os.path.exists(os.path.join(KB, slug, c['dir'], unquote(t['link']))):
                    problems.append(f'{where}: term link missing: {t["link"]}')
    for p, link in check_links():
        problems.append(f'broken link in {p}: {link}')
    return problems


def main():
    data = load_all()
    if '--check' not in sys.argv:
        for slug, d in data.items():
            build_course_index(slug, d)
            for c in d['chapters']:
                split_facts(slug, c)
        build_glossary(data)
        build_search_list(data)
        build_root(data)
    problems = validate(data)
    chs = [c for d in data.values() for c in d['chapters']]
    print(f'chapters={len(chs)} curated={sum(not c["todo"] and not c["auto"] for c in chs)} '
          f'facts={sum(len(c["facts"]) for c in chs)} terms={sum(len(c["terms"]) for c in chs)}')
    for p in problems[:80]:
        print('PROBLEM', p)
    print(f'{len(problems)} problems')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
