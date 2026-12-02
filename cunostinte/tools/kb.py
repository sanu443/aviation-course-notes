"""Query the aviation knowledge base with bounded output (progressive disclosure). Standard library only.

    python tools/kb.py find "QUERY" [-c met] [-n 6]   # L1: ranked pointers, one line each (~300 tokens)
    python tools/kb.py ask  "QUERY" ["SAME QUESTION, TECHNICAL WORDS" ...] [-c met] [-b 3500]
                                                       # L2: curated facts/terms + best passages, at most -b characters (3500)
    python tools/kb.py term "TERM"                     # glossary entries (RO / EN / abbreviation)
    python tools/kb.py toc [met | met/10]              # chapters of a course / leaves of a chapter
    python tools/kb.py facts met/10                    # summary + key facts of one chapter (or one leaf: met/10/01)
    python tools/kb.py show met/10/01 [-s HEADING]     # L3: one leaf, or only the section(s) whose heading matches
    python tools/kb.py figs "QUERY" [-c met]           # figures by caption / description

Queries may be Romanian (diacritics optional) or English. Courses: cga com la met nav po ppz pu pz savannah ulm chest.
"""
import argparse
import difflib
import hashlib
import math
import os
import pickle
import re
import sys
import tempfile
import unicodedata
from collections import Counter, defaultdict
from urllib.parse import unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KB = os.path.join(ROOT, 'kb')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from build_indexes import ROW_RE, TERM_RE, read_index, section  # noqa: E402
from curate import AUTO_MARK, digest_text, manifest, resolve  # noqa: E402
from build_kb import COURSES  # noqa: E402

COURSES = [c for c in COURSES if os.path.exists(os.path.join(KB, c[0], '_manifest.json'))]
SLUGS = [c[0] for c in COURSES]
STOP = set('''a ai al ale am are as asupra au avem aveti ca care ce cea cei cel cele cine cu cum cand cat cate cati da de
deci din dintre dupa ea ei el ele este eu fi fie fara iar in intr intre la lor lui mai ne nu o ori pe pentru poate prin
sa sai sau se si sub sunt te un una unde unei unui va vor ii il i e s the of an and or to for on by with at is are be
what which how why when where does do did can from that this it its as than was were who you your my me i explain
define describe inseamna explica defineste spune zi-mi explici explicati putea sunt era fost fiind avea aibe anume
despre legatura functie atunci cazul caz timpul trebuie face fac facem imi iti ne-am vreau stiu stii rog mi ma care
oare adica numeste numesc reprezinta inseamna folosit folosesc foloseste cineva ceva atat asa acest aceasta acestea
daca pot voie azi nici doar foarte cumva nevoie acestia acel acea aceste functioneaza functioneze functionarea lucreaza calculeaza are este trebui dupa fata'''.split())
FAQ_STOP = set('''a ai al ale am ar as asa au ca cand care ce cu cum da daca de din e ea el este eu fac face fi imi in
intr isi iti la ma mai mi ne nu o pe pentru pot sa sau se si sunt te trebuie un una unei unui voie vreau va avion avionul
avionului zbor zbura ala aia alea ceva cineva dau seama intampla exact oare'''.split())
PASSAGE = 1500   # target characters per passage
WEIGHT = {'fact': 1.25, 'term': 1.3, 'row': 1.1, 'text': 1.0}


def strip_marks(s):
    s = s.replace('ț', 't').replace('ţ', 't').replace('ș', 's').replace('ş', 's')
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()


def fold(s):
    return strip_marks(s).lower()


SUFFIX = re.compile(r'(?:urilor|iilor|elor|ilor|ului|urile|uri|iile|iei|ile|ele|ei|ul|lor|ing|ies|es|ed|ea|ia|ie|ii|'
                    r'[aeius])$')


def stem(w):
    """Light RO/EN stemmer: strip one inflection suffix, keep at least 4 letters."""
    if len(w) <= 4 or any(ch.isdigit() for ch in w):
        return w
    s = SUFFIX.sub('', w)
    return (s if len(s) >= 4 else w[:4])[:9]


def tokens(s):
    s = re.sub(r'\\(?:text|mathrm|mathbf)\{([^}]*)\}', r'\1', s)          # LaTeX: V_{NE} -> VNE
    s = re.sub(r'([A-Za-z])_\{?\s*([A-Za-z0-9]+)\s*\}?', r'\1\2', s)
    out = []
    for w in re.findall(r'[A-Za-z0-9]+', strip_marks(s)):
        t = w.lower()
        if t in STOP:
            if w.isupper() and len(w) > 2:      # VOR (the beacon) is not the verb "vor"
                out.append(t + '_')
        elif len(t) > 1 or t.isdigit():
            out.append(stem(t))
    return out


def make_snippet(text, stems, n):
    """The n-character window of text holding the most distinct query stems."""
    flat = re.sub(r'\s+', ' ', text).strip()
    if len(flat) <= n:
        return flat
    starts = [0] + [m.end() for m in re.finditer(r'(?<=[.;:!?]) (?=\S)', flat)]
    best = max(starts, key=lambda p: (len(stems & set(tokens(flat[p:p + n]))), -p))
    return ('… ' if best else '') + clip(flat[best:], n)


def split_sections(text):
    """Yield (heading path, body) for a leaf text."""
    stack, buf, out = [], [], []
    for line in text.split('\n'):
        m = re.match(r'^(#{1,6})\s+(.*)$', line)
        if m:
            out.append((' › '.join(h for _, h in stack[-2:]), '\n'.join(buf)))
            buf = []
            lvl = len(m.group(1))
            stack = [x for x in stack if x[0] < lvl] + [(lvl, re.sub(r'[*_`]+', '', m.group(2)).strip())]
        else:
            buf.append(line)
    out.append((' › '.join(h for _, h in stack[-2:]), '\n'.join(buf)))
    return [(h, b) for h, b in out if b.strip()]


def chunks(body):
    cur = ''
    for para in body.split('\n'):
        while len(para) > PASSAGE * 1.6:   # very long paragraph: cut at a sentence end
            cut = para.rfind('. ', 0, PASSAGE)
            cut = cut + 1 if cut > PASSAGE // 2 else PASSAGE
            if cur:
                yield cur
                cur = ''
            yield para[:cut]
            para = para[cut:].strip()
        if cur and len(cur) + len(para) > PASSAGE:
            yield cur
            cur = ''
        cur = f'{cur}\n{para}' if cur else para
    if cur.strip():
        yield cur


def collect():
    """All retrievable units: dicts with kind, slug, addr (course/NN/leaf), head, text."""
    units, synonyms = [], []
    for slug in SLUGS:
        for c in manifest(slug)['chapters']:
            base = os.path.join(KB, slug, c['dir'])
            ch = f'{slug}/' + (re.match(r'(p\d-)?\d\d', c['dir']).group(0))
            num = {l['file']: f'{i:02d}' for i, l in enumerate(c['leaves'], 1)}
            idx = read_index(base)
            if c['number'] == 0 or re.search('(?i)bibliograf', c['title']):   # would shadow the real content
                continue
            auto = AUTO_MARK in idx     # verbatim extracts: their text is indexed from the leaves already
            for l in section(idx, 'Key facts').splitlines():
                m = re.match(r'- (.+?)\s*→\s*\[(\d\d)\]', l)
                if m and not auto:
                    units.append({'kind': 'fact', 'slug': slug, 'addr': f'{ch}/{m.group(2)}', 'head': c['title'],
                                  'text': m.group(1), 'extra': ''})
            for l in section(idx, 'Terms').splitlines():
                m = TERM_RE.match(l.strip())
                if m:
                    d = m.groupdict()
                    n = num.get(unquote(d['link']), '01')
                    units.append({'kind': 'term', 'slug': slug, 'addr': f'{ch}/{n}', 'head': c['title'],
                                  'text': f"{d['term']} ({d['paren']}) — {d['defn']}".replace(' (EN: n/a)', ''),
                                  'extra': f"{d['term']} {d['paren']}"})
                    synonyms.append((d['term'], re.sub(r'^EN:\s*', '', d['paren'])))
            rows = {}
            for l in section(idx, 'Leaves').splitlines():
                m = ROW_RE.match(l)
                if m and not auto and 'TODO' not in l:
                    rows[unquote(m['file'])] = (m['covers'].strip(), m['kw'].strip())
            for leaf in c['leaves']:
                n, title = num[leaf['file']], leaf['title']
                cov, kw = rows.get(leaf['file'], ('', ''))
                if cov:
                    units.append({'kind': 'row', 'slug': slug, 'addr': f'{ch}/{n}', 'head': title, 'text': cov,
                                  'extra': kw})
                with open(os.path.join(base, leaf['file']), encoding='utf-8') as f:
                    text = digest_text(f.read())
                for head, body in split_sections(text):
                    for part in chunks(body):
                        if len(part.strip()) > 25:
                            units.append({'kind': 'text', 'slug': slug, 'addr': f'{ch}/{n}', 'head': head or title,
                                          'text': part.strip(), 'extra': f"{c['title']} {title}", 'kw': kw, 'title': title})
    return units, synonyms


def lay_rules():
    """kb/SINONIME.md: everyday wording -> course terms, as (groups of alternative words, added stems, addresses)."""
    out = []
    with open(os.path.join(KB, 'SINONIME.md'), encoding='utf-8') as f:
        for l in f:
            m = re.match(r'- (.+?)\s*=>\s*(.*)$', l.strip())
            if m:
                right = m.group(2)
                out.append(([fold(g).split('/') for g in m.group(1).split()],
                            tokens(re.sub(r'@\S+', ' ', right)), re.findall(r'@(\S+)', right)))
    return out


def word_is(w, alt):
    if alt.endswith('*'):
        return w.startswith(alt[:-1])
    return w == alt or (len(alt) > 4 and stem(w) == stem(alt))


def lay_expand(rules, query):
    """Rules whose words all occur in the query -> added stems, boosted addresses, stems they explain, stems to drop."""
    words = re.findall(r'[a-z0-9]+', fold(query))
    add, addrs, used, drop = set(), {}, set(), set()
    for groups, exp, where in rules:
        hit = [next((w for w in words if any(word_is(w, a) for a in alts)), None) for alts in groups]
        if None in hit:
            continue
        if not exp and not where:       # filler: only as the exact phrase
            if ' '.join(g[0] for g in groups) in ' '.join(words):
                drop.update(stem(w) for w in hit)
            continue
        add.update(exp)
        used.update(stem(w) for w in hit)
        for a in where:
            addrs[a] = max(addrs.get(a, 0), len(groups))
    return add, addrs, used, drop


def faq_stems(s):
    return {stem(w)[:5] for w in re.findall(r'[a-z0-9]+', fold(s)) if w not in FAQ_STOP and len(w) > 1}


def faq_entries():
    """kb/INTREBARI.md: beginner questions -> leaf address, as (address, stems)."""
    out = []
    with open(os.path.join(KB, 'INTREBARI.md'), encoding='utf-8') as f:
        for l in f:
            m = re.match(r'- (\S+/\S+/\d\d): (.+)$', l.strip())
            if m:
                out += [(m.group(1), faq_stems(x)) for x in m.group(2).split('|')]
    return out


def faq_match(faq, query, course):
    """address -> similarity (0..1) of its closest beginner question to the query, rare words counting most."""
    q = faq_stems(query)
    df = Counter(t for _, st in faq for t in st)
    w = {t: math.log(1 + len(faq) / (1 + df[t])) for t in set(df) | q}
    best = {}
    for a, st in faq:
        if not st or course and a.split('/')[0] not in course:
            continue
        common = sum(w[t] for t in st & q)
        sim = common / math.sqrt(sum(w[t] for t in st) * sum(w[t] for t in q)) if common else 0
        if sim > best.get(a, 0):
            best[a] = sim
    return best


def build_index():
    units, synonyms = collect()
    post, lens = defaultdict(list), []
    for i, u in enumerate(units):
        tf = Counter(tokens(u['text']))
        for t in tokens(u['head']):
            tf[t] += 3
        for t in set(tokens(u['extra'])):
            tf[t] += 1
        for t in set(tokens(u.get('kw', ''))):      # curated RO/EN keywords of the leaf: weak boost for all its parts
            tf[t] += 0.5
        lens.append(sum(tf.values()))
        for t, n in tf.items():
            post[t].append((i, n))
    syn = defaultdict(set)      # stem-tuple of one language -> stems of the other
    for ro, en in synonyms:
        alts = [ro] + [p for p in re.split(r'[;/]', en) if p.strip() != 'n/a']
        sets = [tuple(tokens(a)) for a in alts]
        for a in sets:
            for b in sets:
                if a and b and a != b and len(a) <= 4 and len(b) <= 4:
                    syn[a].update(t for t in b if t not in a)
    return {'units': units, 'post': dict(post), 'lens': lens, 'syn': dict(syn), 'lay': lay_rules(), 'faq': faq_entries()}


def load():
    h = hashlib.sha1(KB.encode())
    for base, dirs, files in os.walk(KB):
        dirs.sort()
        for f in sorted(files):
            if f.endswith('.md') or f == '_manifest.json':
                st = os.stat(os.path.join(base, f))
                h.update(f'{base}/{f}:{st.st_mtime_ns}:{st.st_size}'.encode())
    with open(os.path.abspath(__file__), 'rb') as f:
        h.update(f.read())
    key = h.hexdigest()
    # Per-user cache in the OS temp directory, so the repository stays free of generated binaries.
    try:
        tmp = tempfile.gettempdir()
    except OSError:     # read-only sandbox (Codex): nothing is writable, but a cache written earlier can still be read
        tmp = os.environ.get('TEMP') or os.environ.get('TMP') or os.path.dirname(KB)
    cache = os.path.join(tmp, f'aviation-kb-{hashlib.sha1(KB.encode()).hexdigest()[:10]}.pickle')
    try:
        with open(cache, 'rb') as f:
            data = pickle.load(f)
        if data['key'] == key:
            return data
    except Exception:
        pass
    data = build_index()
    data['key'] = key
    try:
        with open(cache, 'wb') as f:
            pickle.dump(data, f)
    except OSError:
        pass
    return data


def fix_typo(t, vocab):
    if len(t) < 5:
        return t
    close = difflib.get_close_matches(t, [v for v in vocab if v[0] == t[0] and abs(len(v) - len(t)) < 3], 1, 0.8)
    return close[0] if close else t


def search(data, query, course=None):
    add, addrs, used, drop = lay_expand(data['lay'], query)
    q = [t if t in data['post'] or t in used else fix_typo(t, data['post'])
         for t in tokens(query) if t not in drop]
    weights = Counter()
    for t in q:
        weights[t] = 0.6 if t in used and t not in add else 1.0     # everyday word the course says differently
    if 'vor_' not in weights and re.search(r'\bvor\b', fold(query)):
        weights['vor_'] = 0.8
    if not course and 'savannah' in fold(query):
        course = {'savannah'}
    if not course and re.search(r'\b(chestionar\w*|grila|grile|quiz)\b', fold(query)):
        course = {'chest'}
    if course == {'savannah'} and len(weights) > 1:     # the name is in every page: it must not decide the ranking
        weights.pop(stem('savannah'), None)
    for n in range(1, 5):                      # expand n-grams of the query through the glossary
        for i in range(len(q) - n + 1):
            for t in data['syn'].get(tuple(q[i:i + n]), ()):
                weights[t] = max(weights[t], 0.45 if n == 1 else 0.6)
    for t in add:
        weights[t] = max(weights[t], 0.7)
    units, post, lens = data['units'], data['post'], data['lens']
    avg, N = sum(lens) / len(lens), len(units)
    score, matched = defaultdict(float), defaultdict(float)
    for t, w in weights.items():
        pl = post.get(t, ())
        idf = math.log(1 + (N - len(pl) + 0.5) / (len(pl) + 0.5))
        for i, tf in pl:
            if course and units[i]['slug'] not in course:
                continue
            score[i] += w * idf * tf * 2.2 / (tf + 1.2 * (0.25 + 0.75 * max(lens[i], 25) / avg))
            matched[i] += w
    total = sum(weights.values()) or 1
    pairs = list(zip(q, q[1:]))
    for i, _ in sorted(score.items(), key=lambda x: -x[1])[:150]:    # adjacent query words found adjacent in the text
        toks = tokens(units[i]['head'] + ' ' + units[i]['text'])
        near = set(zip(toks, toks[1:]))
        title = set(tokens(units[i]['head'] + ' ' + units[i].get('title', '')))
        leaf = [x for x in tokens(units[i].get('title', '')) if not x.isdigit()]
        score[i] *= 1 + 0.6 * len(title & set(q)) / max(1, len(set(q)))             + 0.6 * len(set(leaf) & set(q)) / max(2, len(leaf))     # the question names this section / this leaf
        score[i] *= 1 + 0.3 * sum(p in near for p in pairs)
    for i in score:     # reward covering the whole query, prefer curated units, demote question banks
        score[i] *= (0.4 + 0.6 * min(1.0, matched[i] / max(1.0, min(total, len(q))))) * WEIGHT[units[i]['kind']]
        if units[i]['kind'] == 'text' and re.search(r'(?i)[îi]ntreb[ăa]ri|review', units[i]['head']):
            score[i] *= 0.45
        if not course and units[i]['slug'] == 'savannah':      # one aircraft manual: only when asked for it
            score[i] *= 0.5
        if not course and units[i]['slug'] == 'chest' and (len(q) < 5 or matched[i] < 0.85 * total):     # exam bank: near-verbatim questions only
            score[i] *= 0.45
        boost = [n for a, n in addrs.items() if (units[i]['addr'] + '/').startswith(a + '/')]
        if boost:       # places the everyday wording points to
            score[i] *= 1.7 if max(boost) > 1 else 1.4
    top, by_addr = max(score.values(), default=1.0), defaultdict(list)
    for i in score:
        by_addr[units[i]['addr']].append(i)
    for a, sim in faq_match(data['faq'], query, course).items():    # a beginner question much like this one points here
        if sim < 0.45:
            continue
        mine = by_addr.get(a) or [i for i, u in enumerate(units) if u['addr'] == a][:1]
        hi = max((score[i] for i in mine), default=0) or 1.0
        for i in mine:
            score[i] += 1.4 * sim ** 1.5 * top * (score[i] / hi if score[i] else 1.0)
    return sorted(score.items(), key=lambda x: -x[1])


def clip(s, n):
    s = re.sub(r'\s+', ' ', s).strip()
    return s if len(s) <= n else s[:n].rsplit(' ', 1)[0] + ' …'


def courses(arg):
    if not arg:
        return None
    sel = arg.split(',')
    bad = [s for s in sel if s not in SLUGS]
    if bad:
        raise SystemExit(f'unknown course {bad}; use: {" ".join(SLUGS)}')
    return set(sel)


def cmd_find(a):
    data = load()
    seen, shown = {}, 0
    for i, s in search(data, a.query, courses(a.course)):
        u = data['units'][i]
        if u['addr'] in seen:
            continue
        seen[u['addr']] = 1
        print(f"{u['addr']}  [{clip(u['head'], 60)}]  {make_snippet(u['text'], set(tokens(a.query)), 130)}")
        shown += 1
        if shown >= a.n:
            break
    if not shown:
        print('no match — try other words (RO or EN) or `toc`')


def merged(data, queries, course):
    """Hits of several wordings of one question: scores are scaled to each wording's best hit, then added up."""
    if len(queries) == 1:
        return search(data, queries[0], course)
    total = defaultdict(float)
    for q in queries:
        hits = search(data, q, course)
        for i, s in hits[:200]:
            total[i] += (s / hits[0][1]) ** 2
    return sorted(total.items(), key=lambda x: -x[1])


def unknown_words(data, queries):
    """Content words of the question that occur nowhere in the courses, not even after everyday-word rules."""
    out = []
    for q in queries:
        _, _, used, drop = lay_expand(data['lay'], q)
        for w in re.findall(r'[^\W\d_]{4,}', q):
            t = tokens(w)
            if t and t[0] not in data['post'] and t[0] not in used and t[0] not in drop and w.lower() not in out:
                out.append(w.lower())
    return out[:6]


def leaf_title(addr):
    slug, _, ch = resolve(addr.rsplit('/', 1)[0])
    return ch['leaves'][int(addr.rsplit('/', 1)[1]) - 1]['title']


def cmd_ask(a):
    data = load()
    queries = [a.query] if isinstance(a.query, str) else a.query
    course = courses(a.course)
    if course and course - {'savannah', 'chest'}:      # `ulm` holds the exam answers of every AR subject: a course filter keeps it
        course |= {'ulm'}
    hits = merged(data, queries, course)
    if not hits:
        print('no match — try other words (RO or EN) or `toc`')
        return
    stems = {t for q in queries for t in tokens(q)}
    budget, top = a.budget, hits[0][1]
    curated = [data['units'][i] for i, s in hits[:80] if data['units'][i]['kind'] in ('fact', 'term')
               and s > 0.5 * top][:9]
    texts = [(i, s) for i, s in hits if data['units'][i]['kind'] == 'text']
    passages = [data['units'][i] for i, s in texts if s > 0.6 * texts[0][1]][:4]   # weak passages are noise
    out, used = [], 0
    unknown = unknown_words(data, queries)
    if unknown:
        out.append(f"(Cuvinte care nu apar în cursuri: {', '.join(unknown)}. Încearcă sinonime; dacă subiectul depinde "
                   "de ele, poate nu e în curs.)")
    for u in curated:
        line = f"- {u['text']}  ({u['addr']})"
        if used + len(line) > budget * 0.6:
            continue
        out.append(line)
        used += len(line)
    for u in passages:
        room = budget - used - 90
        if room < 250:
            break
        txt = u['text'] if len(u['text']) <= room else make_snippet(u['text'], stems, room)
        block = f"\n[{u['addr']} · {clip(u['head'], 70)}]\n{txt}"
        out.append(block)
        used += len(block)
    shown = {u['addr'] for u in curated + passages}
    near = Counter()        # beginner questions close to this one, then the next best pages
    for q in queries:
        for ad, sim in faq_match(data['faq'], q, course).items():
            if sim >= 0.3 and ad not in shown:
                near[ad] = max(near[ad], sim)
    more = [ad for ad, _ in near.most_common(3)]
    for i, _ in hits[:40]:
        ad = data['units'][i]['addr']
        if len(more) < 5 and ad not in shown and ad not in more:
            more.append(ad)
    said = ' '.join(u['text'] for u in curated + passages)
    figs = figures_about([u['addr'] for u in passages + curated], said, word_weight(data), ' '.join(queries))
    if figs:
        out.append('\nFiguri lângă aceste pasaje (doar dacă arată exact ce explici: anunță figura în text, apoi copiază rândul imediat după acel paragraf):')
        out += [f"{fig_md(f)} ({f['addr']})" for f in figs]
    if more:
        out.append('\nAlte pagini posibile: ' + ' · '.join(f'{ad} {clip(leaf_title(ad), 45)}' for ad in more))
    if len(queries) == 1:       # agents may hold an older AGENTS.md: the tool itself says how to go on
        out.append('\nNeclar sau incomplet? ask "întrebarea" "termeni tehnici" "alt sens" (se combină) sau show '
                   '<adresă>. Înainte de „nu e în curs”: toc <curs>/<capitol> + show.')
    print('\n'.join(out).strip())


def cmd_term(a):
    q = tokens(a.query)
    data = load()
    exact, part = [], []
    for u in data['units']:
        if u['kind'] != 'term':
            continue
        names = [tuple(tokens(x)) for x in re.split(r'\(EN:|;|\)', u['extra'])]
        if tuple(q) in names:
            exact.append(u)
        elif q and set(q) <= set(tokens(u['extra'])):
            part.append(u)
    for u in (exact + part)[:a.n]:
        print(f"- {u['text']}  ({u['addr']})")
    if not exact and not part:
        print('no glossary entry — use `ask`')


def leaf_path(addr):
    parts = addr.strip('/').split('/')
    if len(parts) != 3:
        raise SystemExit('leaf address is course/chapter/leaf, e.g. met/10/01')
    slug, _, ch = resolve('/'.join(parts[:2]))
    hits = [l for i, l in enumerate(ch['leaves'], 1) if parts[2] in (f'{i:02d}', str(i), l['file'])]
    if not hits:
        raise SystemExit(f'{addr}: no such leaf; leaves here are 01..{len(ch["leaves"]):02d}, see `toc {"/".join(parts[:2])}`')
    return os.path.join(KB, slug, ch['dir'], hits[0]['file'])


# ---- figures beside the text they illustrate ----
IMG_RE = re.compile(r'!\[([^\]]*)\]\(([^)]+)\)')
MARK_RE = re.compile(r'⟦(\d+)⟧')
FIG_NO = re.compile(r'\bfig(?:ur(?:a|ii|ile|ilor)|\.)?\s*(\d+(?:[.\-]\d+)*)', re.I)
EMBLEM = '935eed7a'       # the logo in every course header
FIGS = {}


def leaf_figures(addr):
    """Digest of a leaf with a ⟦n⟧ mark at each figure, and the figures: file, caption, text around, all from the course."""
    if addr not in FIGS:
        with open(leaf_path(addr), encoding='utf-8') as f:
            text = f.read()
        found = []

        def mark(m):
            found.append((re.sub(r'^(\.\./)+', '', unquote(m[2])), m[1]))
            return f'⟦{len(found) - 1}⟧' + m[0]
        lines = digest_text(IMG_RE.sub(mark, text)).split('\n')
        plain = [MARK_RE.sub('', l).strip() for l in lines]
        captions = {i for i, l in enumerate(plain) if re.match(r'\W*(?:Fig(?:ura|\.)?\s*\d|Foto\b)', l, re.I) and len(l) < 200}
        figs, head = [], ''
        for i, l in enumerate(lines):
            if l.startswith('#'):
                head = re.sub(r'[#*_`]+', '', plain[i]).strip()
            for n in map(int, MARK_RE.findall(l)):
                path, alt = found[n]
                if os.path.basename(path).startswith(EMBLEM):
                    continue
                cap = ''
                for j in range(i, min(i + 5, len(lines))):      # short labels may stand between a figure and its caption
                    if j in captions:
                        cap = plain[j]
                        break
                    if plain[j].startswith('#') or len(plain[j]) > 80:
                        break
                body = lambda j: plain[j] and j not in captions and not plain[j].startswith('#')
                near, size = set(), 0
                for j in range(i, -1, -1):              # the paragraph(s) just before the figure, inside its section
                    if plain[j].startswith('#') or size > 200:
                        break
                    if body(j):
                        near.add(j)
                        size += len(plain[j])
                after = next((j for j in range(i + 1, len(lines)) if body(j) or plain[j].startswith('#')), None)
                if after is not None and not plain[after].startswith('#'):
                    near.add(after)
                no = FIG_NO.search(cap)
                if no:                                  # paragraphs that name it: "în figura 10.3"
                    near |= {j for j in range(len(lines)) if body(j) and no[1] in [x.rstrip('.') for x in FIG_NO.findall(plain[j])]}
                figs.append({'path': path, 'addr': addr, 'n': n, 'head': head, 'alt': alt,
                             'caption': re.sub(r'[\[\]|*_$`<>]', '', cap).strip()[:120], 'near': [plain[j] for j in sorted(near)]})
        FIGS[addr] = ('\n'.join(lines), figs)
    return FIGS[addr]


def fig_md(f):
    """A figure as Markdown, path relative to this folder."""
    return f"![{f['caption'] or clip(f['head'], 80)}](<{f['path']}>)"


def figures_about(addrs, text, idf, query='', limit=4, least=0.45):
    """Figures whose own paragraph is what `text` talks about, best first (idf: how rare each word is)."""
    said, asked, out = set(tokens(text)), set(tokens(query)), []
    for addr in dict.fromkeys(addrs):
        for f in leaf_figures(addr)[1]:
            best = 0
            for par in f['near'] + [f['caption']]:
                t = {x for x in tokens(par) if not x.isdigit()}
                if len(t) >= (3 if par == f['caption'] else 4):
                    best = max(best, sum(idf(x) for x in t & said) / sum(idf(x) for x in t))
            if best >= least:
                words = set(tokens(f['caption'] + ' ' + f['head']))
                out.append((best + sum(idf(x) for x in asked & words) / 10, f))
    out.sort(key=lambda x: -x[0])
    return list({f['path']: f for _, f in out}.values())[:limit]


def word_weight(data):
    n = len(data['units'])
    return lambda t: math.log(1 + n / (1 + len(data['post'].get(t, ()))))


def cmd_show(a):
    with open(leaf_path(a.addr), encoding='utf-8') as f:
        text = f.read()
    body = text
    if not a.raw:       # figures stay where they are in the course, as Markdown ready for the answer
        body, figs = leaf_figures(a.addr)
        here = {f['n']: f for f in figs}
        body = MARK_RE.sub(lambda m: fig_md(here[int(m[1])]) if int(m[1]) in here else '', body)
    if a.section:
        want = fold(a.section)
        picked = [f'## {h}\n{b.strip()}' for h, b in split_sections(body) if want in fold(h)]
        body = '\n\n'.join(picked) or 'no such heading; headings here:\n' + '\n'.join(
            '- ' + h for h, _ in split_sections(body))
    elif len(body) > 7000:
        heads = [h.split(' › ')[-1] for h, _ in split_sections(body) if h]
        if len(heads) > 3:
            print(f"(Secțiuni: {' | '.join(clip(h, 60) for h in heads)}. Doar una: show {a.addr} -s TITLU)")
    print(body)


def cmd_toc(a):
    if not a.addr:
        for slug, _, ro, en in COURSES:
            print(f'{slug:9} {ro} / {en} ({sum(1 for c in manifest(slug)["chapters"] if c["number"])} chapters)')
    elif '/' not in a.addr:
        for c in manifest(a.addr)['chapters']:
            if c['number']:
                print(f"{a.addr}/{re.match(r'(p\d-)?\d\d', c['dir']).group(0)}  {c['title']}  ({len(c['leaves'])} leaves)")
    else:
        _, _, ch = resolve(a.addr)
        for i, l in enumerate(ch['leaves'], 1):
            print(f"{i:02d} {clip(' · '.join(l['headings']) or l['title'], 220)}  ({l['chars']} chars)")


def cmd_facts(a):
    parts = a.addr.strip('/').split('/')
    if len(parts) < 2:
        raise SystemExit('facts needs a chapter or a leaf, e.g. `facts met/10` or `facts met/10/02`; chapters: `toc met`')
    slug, _, ch = resolve('/'.join(parts[:2]))
    t = read_index(os.path.join(KB, slug, ch['dir']))
    facts = [(re.findall(r'\[(\d\d)\]\(', l.rpartition('→')[2]), re.sub(r'\[(\d\d)\]\([^)]+\)', r'\1', l))
             for l in section(t, 'Key facts').splitlines() if l.startswith('- ')]
    if len(parts) > 2:
        print('\n'.join(l for refs, l in facts if parts[2].zfill(2) in refs) or 'no facts for this leaf — use `show`')
        return
    print(re.search(r'^\*\*Summary:\*\*\s*(.+)$', t, re.M).group(1))
    if sum(len(l) for _, l in facts) <= 9000:
        print('\n'.join(l for _, l in facts))
        return
    print(f'{len(facts)} fapte, prea multe pentru o listă; alege fișierul și cere `facts {slug}/{parts[1]}/NN`:')
    for l in section(t, 'Leaves').splitlines():
        m = ROW_RE.match(l)
        if m:
            n = m['file'][:2]
            print(f"{n} ({sum(n in refs for refs, _ in facts)} fapte) {clip(m['covers'], 220)}")


def cmd_figs(a):
    q, sel, hits = set(tokens(a.query)), courses(a.course), []
    for slug in SLUGS:
        if sel and slug not in sel:
            continue
        with open(os.path.join(KB, slug, 'FIGURES.md'), encoding='utf-8') as f:
            for l in f:
                m = re.match(r'\| \[([^\]]+)\]\([^)]*\) \| (.*?) \| (.*) \| \[[^\]]*\]\(([^)]+)\) \|', l)
                if m:
                    ch, _, leaf = m[1].partition('/')
                    addr = f"{slug}/{re.match(r'(p[0-9]-)?[0-9]{2}', ch)[0]}/{leaf[:2]}"
                    name = unquote(m[4]).rsplit('/', 1)[-1]
                    fig = next((f for f in leaf_figures(addr)[1] if f['path'].endswith(name)), None)
                    if not fig:
                        continue
                    s = len(q & set(tokens(fig['caption'] + ' ' + fig['head']))) * 2 + len(q & set(tokens(m[3] + ' ' + m[1])))
                    if s:
                        hits.append((s, f"{fig_md(fig)} ({addr}) | {clip(m[3], 120)}"))
    for _, h in sorted(hits, key=lambda x: -x[0])[:a.n]:
        print(h)
    if not hits:
        print('no figure matches')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    for name, fn in (('find', cmd_find), ('ask', cmd_ask), ('term', cmd_term), ('figs', cmd_figs)):
        p = sub.add_parser(name)
        p.set_defaults(fn=fn)
        p.add_argument('query', nargs='+' if name == 'ask' else None)
        p.add_argument('-c', '--course')
        p.add_argument('-n', type=int, default=6)
        p.add_argument('-b', '--budget', type=int, default=3500)
    for name, fn in (('toc', cmd_toc), ('facts', cmd_facts), ('show', cmd_show)):
        p = sub.add_parser(name)
        p.set_defaults(fn=fn)
        p.add_argument('addr', nargs='?' if name == 'toc' else None)
        p.add_argument('-s', '--section')
        p.add_argument('--raw', action='store_true', help='keep figure links and descriptions')
    a = ap.parse_args()
    a.fn(a)


if __name__ == '__main__':
    main()
