"""Curation helper: read chapters cheaply, write their INDEX.md in the strict format of CURATION_GUIDE.md.

    python tools/curate.py status                     # which chapters are still uncurated
    python tools/curate.py digest met/10 [met/11 ...] # chapter text without figure OCR/descriptions, page furniture
    python tools/curate.py digest met/11 --from 3 --to 5   # only leaves 03..05
    python tools/curate.py write < notes.txt          # generate chapter INDEX.md files from compact notes
    python tools/curate.py check met/10               # facts with numbers that are not in the cited leaf; thin leaves
    python tools/curate.py auto                       # extractive index for every chapter not curated yet

A chapter is addressed as <course>/<unique dir prefix>, e.g. `nav/p1-04`, `pu/09`.

Notes format (UTF-8; several chapters per file; one item per line):

    @ met/10
    S summary, one line, at most 70 words
    F 01 key fact (leaf number first; several leaves allowed: 01,03)
    L 01 what the leaf covers || keyword, keyword, ...
    T 02 Romanian term | english term; ABBR | definition
"""
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_indexes import read_index  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KB = os.path.join(ROOT, 'kb')
AUTO_MARK = '<!-- auto -->'    # chapter index produced by `auto`; still waiting for a curator
IMG = re.compile(r'!\[([^\]]*)\]\([^)]+\)')


def manifest(slug):
    with open(os.path.join(KB, slug, '_manifest.json'), encoding='utf-8') as f:
        return json.load(f)


def resolve(addr):
    """'met/10' -> (slug, manifest, chapter)."""
    slug, prefix = addr.strip().strip('/').split('/', 1)
    man = manifest(slug)
    hits = [c for c in man['chapters'] if c['dir'] == prefix] or \
           [c for c in man['chapters'] if c['dir'].startswith(prefix)]
    if len(hits) != 1:
        raise SystemExit(f'{addr}: {len(hits)} chapters match')
    return slug, man, hits[0]


def digest_text(text):
    """Drop figure OCR/description blocks (image line ... repeated alt line), headers and page furniture."""
    lines = text.split('\n')
    if lines and lines[0].startswith('🧭'):
        lines = lines[4:]
    out, i = [], 0
    while i < len(lines):
        s = lines[i].strip()
        m = IMG.search(s)
        if m:
            alt = IMG.findall(s)[-1].strip()
            rest = IMG.sub('', s).strip()
            end = next((j for j in range(i + 1, min(i + 60, len(lines)))
                        if alt and lines[j].strip() == alt), None)
            if rest:
                out.append(rest)
            i = (end if end is not None else i) + 1
            continue
        s = re.sub(r'<[^>]+>', ' ', lines[i].rstrip())
        if s.startswith('|'):
            if re.fullmatch(r'[|\s:\-]+', s):
                i += 1
                continue
            s = re.sub(r'\s*\|\s*', '|', s)
        if s.strip():
            out.append(re.sub(r'[ \t]{2,}', ' ', s))
        i += 1
    return '\n'.join(out)


def cmd_digest(args):
    lo, hi, addrs = 0, 999, []
    it = iter(args)
    for a in it:
        if a == '--from':
            lo = int(next(it))
        elif a == '--to':
            hi = int(next(it))
        else:
            addrs.append(a)
    for addr in addrs:
        slug, _, ch = resolve(addr)
        print(f'@@ {slug}/{ch["dir"]}')
        for n, leaf in enumerate(ch['leaves'], 1):
            if lo <= n <= hi:
                with open(os.path.join(KB, slug, ch['dir'], leaf['file']), encoding='utf-8') as f:
                    print(f'== {n:02d}\n' + digest_text(f.read()))


def is_curated(path):
    with open(path, encoding='utf-8') as f:
        t = f.read()
    return 'TODO' not in t and 'curator-notes' not in t and AUTO_MARK not in t


def cmd_status(_):
    todo, total = [], 0
    for mf in sorted(glob.glob(os.path.join(KB, '*', '_manifest.json'))):
        man = manifest(os.path.basename(os.path.dirname(mf)))
        for c in man['chapters']:
            total += 1
            if not is_curated(os.path.join(KB, man['slug'], c['dir'], 'INDEX.md')):
                todo.append((man['slug'] + '/' + c['dir'], len(c['leaves']), sum(l['chars'] for l in c['leaves'])))
    for a, n, s in todo:
        print(f'{a}  leaves={n} chars={s}')
    print(f'{total - len(todo)}/{total} chapters curated')


def parse_notes(text):
    chapters, cur = [], None
    for no, line in enumerate(text.lstrip('\ufeff').splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        if line.startswith('@'):
            cur = {'addr': line[1:].strip(), 'S': '', 'F': [], 'L': {}, 'T': []}
            chapters.append(cur)
            continue
        k, _, rest = line.partition(' ')
        if cur is None or k not in ('S', 'F', 'L', 'T'):
            raise SystemExit(f'line {no}: cannot parse: {line[:80]}')
        if k == 'S':
            cur['S'] = rest
            continue
        ref, _, rest = rest.partition(' ')
        if not re.fullmatch(r'\d\d(,\d\d)*', ref):
            raise SystemExit(f'line {no}: bad leaf ref {ref!r}')
        if k == 'F':
            cur['F'].append((ref.split(','), rest))
        elif k == 'L':
            cov, sep, kw = rest.partition('||')
            if not sep:
                raise SystemExit(f'line {no}: L needs "covers || keywords"')
            cur['L'][ref] = (cov.strip().replace('|', '/'), kw.strip().replace('|', '/'))
        else:
            p = [x.strip() for x in rest.split('|')]
            if len(p) != 3:
                raise SystemExit(f'line {no}: T needs "term | en; ABBR | definition"')
            cur['T'].append((ref, *p))
    return chapters


DEF_LINE = re.compile(r'^[-•\s]*[*_]{1,3}([^*_]{3,50}?)\s*[:=–-]?\s*[*_]{1,3}\s*(?:\([^)]*\)\s*)?'
                      r'(?:[-=:–—]|este|reprezintă|este definit[ăa]? ca)\s+(.{25,260}?)(?:\.|;|$)')
FACT = re.compile(r'(?i)\b(se numește|poartă denumirea|reprezintă|este definit|se definește|trebuie să|este interzis|'
                  r'nu trebuie|maxim|minim|cel puțin|cel mult)')
NUM = re.compile(r'\d+([.,]\d+)?\s?(°|%|ft|m\b|km|NM|kt|hPa|mb|MHz|kHz|ore|minute|kg|l\b|ani|zile|g\b)')


def auto_chapter(slug, man, ch):
    """Extractive index: headings as 'covers', definitions and number-bearing sentences quoted from the course."""
    facts, terms, rows, heads, seen = [], [], [], [], set()
    for i, l in enumerate(ch['leaves'], 1):
        with open(os.path.join(KB, slug, ch['dir'], l['file']), encoding='utf-8') as f:
            text = digest_text(f.read())
        hs = [h for h in dict.fromkeys(re.sub(r'^[\d.]+\s*', '', x).strip() for x in l['headings'])
              if len(h) > 2 and not re.search('(?i)aeroclubul|note de curs', h)]
        heads += hs
        nice = ' · '.join(hs[:14]) or re.sub(r'^[\d.]+\s*', '', l['title'])
        marked = [m.strip(' .:') for m in re.findall(r'[*_]{1,3}([^*_\n]{4,40})[*_]{1,3}', text)]
        kws = list(dict.fromkeys(hs[:8] + [m for m in marked if not re.match(r'(?i)fig', m)]))[:14]
        rows.append((nice.replace('|', '/'), (', '.join(kws) or nice).replace('|', '/')))
        for line in text.split('\n'):
            m = DEF_LINE.match(line)
            if m and fold_key(m.group(1)) not in seen and not re.match(r'(?i)fig|not[ăa]|exemplu', m.group(1)):
                seen.add(fold_key(m.group(1)))
                terms.append((i, m.group(1).strip(), clip_words(re.sub(r'[*_|]+', '', m.group(2)), 28)))
        if len(text) < 80:
            continue
        cand = []
        for sent in re.split(r'(?<=[.!?])\s+|\n', re.sub(r'[*_]+', '', text)):
            s = sent.strip(' -•')
            if 45 <= len(s) <= 260 and not s.startswith(('|', '#', 'Fig')) and '?' not in s and s[:1].isupper():
                score = 2 * bool(NUM.search(s)) + 2 * bool(FACT.search(s))
                if score >= 2:
                    cand.append((score, s))
        top = sorted(cand, key=lambda x: -x[0])[:max(2, min(4, 16 // len(ch['leaves']) + 1))]
        facts += [(i, s) for _, s in cand if (_, s) in top][:4]
    files = [l['file'] for l in ch['leaves']]
    topics = '; '.join(list(dict.fromkeys(h for h in heads if not re.search('(?i)glosar|întrebări', h)))[:14])
    out = [f'🧭 Path: [KB](../../../INDEX.md) › [{man["title_ro"]}](../INDEX.md) › {ch["title"]}', '',
           f'# {ch["title"]}', '', AUTO_MARK, '',
           f'> Sursă: `{man["source"]}` liniile {ch["lines"][0]}–{ch["lines"][1]}', '',
           f'**Summary:** Capitolul tratează: {clip_words(topics.replace("|", "/"), 70) or ch["title"]}.', '',
           '## Key facts', '']
    out += [f'- {s} → [{i:02d}]({files[i - 1]})' for i, s in facts[:22]] or [f'- Vezi fișierele de mai jos. → [01]({files[0]})']
    out += ['', '## Leaves', '', '| File | Covers | Keywords (RO / EN) | Fig. |', '|---|---|---|---|']
    out += [f'| [{l["file"]}]({l["file"]}) | {c} | {k} | {l["figures"]} |' for l, (c, k) in zip(ch['leaves'], rows)]
    out += ['', '## Terms', '']
    out += [f'- **{t}** (EN: n/a) — {d}. → [{i:02d}]({files[i - 1]})' for i, t, d in terms[:30]] or ['None.']
    return '\n'.join(out) + '\n'


def fold_key(s):
    return re.sub(r'\W+', '', s.lower())


def clip_words(s, n):
    w = s.split()
    return ' '.join(w[:n]) + (' …' if len(w) > n else '')


def cmd_auto(_):
    n = 0
    for mf in sorted(glob.glob(os.path.join(KB, '*', '_manifest.json'))):
        man = manifest(os.path.basename(os.path.dirname(mf)))
        for ch in man['chapters']:
            path = os.path.join(KB, man['slug'], ch['dir'], 'INDEX.md')
            if not is_curated(path):
                with open(path, 'w', encoding='utf-8', newline='\n') as f:
                    f.write(auto_chapter(man['slug'], man, ch))
                n += 1
    print(f'{n} automatic chapter indexes written')


def render(n, slug, man, ch):
    files = {f'{i:02d}': l['file'] for i, l in enumerate(ch['leaves'], 1)}
    missing = [k for k in files if k not in n['L']]
    refs = {r for rs, _ in n['F'] for r in rs} | set(n['L']) | {t[0] for t in n['T']}
    if missing or not refs <= set(files) or not n['S'] or not n['F']:
        raise SystemExit(f'{n["addr"]}: missing L for {missing}, unknown refs {sorted(refs - set(files))}, '
                         f'summary={bool(n["S"])} facts={len(n["F"])}')

    def link(r):
        return f'[{r}]({files[r]})'

    out = [f'🧭 Path: [KB](../../../INDEX.md) › [{man["title_ro"]}](../INDEX.md) › {ch["title"]}', '',
           f'# {ch["title"]}', '',
           f'> Sursă: `{man["source"]}` liniile {ch["lines"][0]}–{ch["lines"][1]}', '',
           f'**Summary:** {n["S"]}', '', '## Key facts', '']
    out += [f'- {t} → {" ".join(link(r) for r in rs)}' for rs, t in n['F']]
    out += ['', '## Leaves', '', '| File | Covers | Keywords (RO / EN) | Fig. |', '|---|---|---|---|']
    for i, l in enumerate(ch['leaves'], 1):
        cov, kw = n['L'][f'{i:02d}']
        out.append(f'| [{l["file"]}]({l["file"]}) | {cov} | {kw} | {l["figures"]} |')
    out += ['', '## Terms', '']
    out += [f'- **{t}** (EN: {en}) — {d} → {link(r)}' for r, t, en, d in n['T']] or ['None.']
    return '\n'.join(out) + '\n'


def cmd_write(_):
    jobs = []
    for n in parse_notes(sys.stdin.buffer.read().decode('utf-8')):
        slug, man, ch = resolve(n['addr'])
        jobs.append((n, slug, ch, render(n, slug, man, ch)))  # validate everything before writing anything
    for n, slug, ch, content in jobs:
        with open(os.path.join(KB, slug, ch['dir'], 'INDEX.md'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(content)
        words = len(n['S'].split())
        print(f'wrote {slug}/{ch["dir"]}: facts={len(n["F"])} terms={len(n["T"])} summary={words}w')


NUMBER = re.compile(r'\d+(?:[.,]\d+)*')


def numbers(s):
    return {re.sub(r'[.,\s]', '', n).lstrip('0') for n in NUMBER.findall(s)}


def cmd_check(args):
    """Mechanical proof-reading of curated facts: every number must be in the cited leaf, every leaf needs enough facts."""
    for addr in args:
        slug, _, ch = resolve(addr)
        base = os.path.join(KB, slug, ch['dir'])
        lines = [l for l in read_index(base).splitlines() if l.startswith('- ') and '→' in l]
        count, bad = {}, 0
        for i, l in enumerate(ch['leaves'], 1):
            with open(os.path.join(base, l['file']), encoding='utf-8') as f:
                raw = f.read()
            count[f'{i:02d}'] = [0, len(digest_text(raw)), numbers(raw) | numbers(re.sub(r'(?<=\d)\s+(?=\d)', '', raw))]
        for l in lines:
            text, _, refs = l.rpartition('→')
            refs = [r for r in re.findall(r'\[(\d\d)\]', refs) if r in count]
            have = set().union(*(count[r][2] for r in refs)) if refs else set()
            miss = [n for n in numbers(text) if n and len(n) > 1 and n not in have]
            if not l.startswith('- **'):
                for r in refs:
                    count[r][0] += 1
            if miss:
                bad += 1
                print(f'{addr} {refs} numbers {miss} not in leaf: {text[2:140]}')
        for r, (n, size, _) in count.items():
            if n < size / 1500:
                print(f'{addr}/{r} thin: {n} facts for {size} chars')
        print(f'{addr}: {sum(c[0] for c in count.values())} facts, {bad} with unmatched numbers')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    cmds = {'digest': cmd_digest, 'status': cmd_status, 'write': cmd_write, 'auto': cmd_auto, 'check': cmd_check}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds:
        raise SystemExit(__doc__)
    cmds[sys.argv[1]](sys.argv[2:])
