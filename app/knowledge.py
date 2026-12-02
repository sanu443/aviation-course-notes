"""What the interface itself needs from the course folder: figures, source pages, exam questions.

The assistant does not use this module: it is Copilot CLI running in the same folder (agent.py).
"""
import glob
import math
import os
import random
import re
import sys
import threading
from collections import Counter
from urllib.parse import unquote

# Standard-library modules used by tools/*.py; listed so that PyInstaller bundles them.
import argparse, difflib, hashlib, json, pickle, shutil, tempfile, types, unicodedata  # noqa: E401,F401
from collections import defaultdict  # noqa: F401

IMG = re.compile(r'!\[([^\]]*)\]\(([^)]+)\)')
BLOCKS = re.compile(r'\n\s*\n')     # a page's blocks (paragraph, list, table); app.js splits the same way
CAPTION = re.compile(r'\W*Fig(ura|\.)?\s*\d', re.I)
ADDR = re.compile(r'\b(cga|com|la|met|nav|po|ppz|pu|pz|savannah|ulm|chest)/((?:p\d-)?\d\d)/(\d\d)\b')
FIG_WORDS = {'fig', 'figur', 'figu', 'foto'}
LOGO = '935eed7a'           # the emblem in every course header
UNOFFICIAL = os.path.join('Chestionare-neoficiale-aerodrombarza', 'intrebari-noi.md')
COURSE_OF = {'1': 'la', '2': 'cga', '3': 'ppz', '4': 'pu', '5': 'met', '6': 'nav', '7': 'po', '8': 'pz', '9': 'com'}
LAST = re.compile(r'(toate|ambele|nici ?un|variantele|răspunsurile)\b.*\b(variant|răspuns|enumerate|corecte|greşite|greșite|mai sus)',
                  re.I)


class Knowledge:
    def __init__(self, root):
        self.root = os.path.abspath(root)
        sys.path.insert(0, os.path.join(self.root, 'tools'))
        sys.dont_write_bytecode = True
        import kb
        self.kb = kb
        self._lock = threading.Lock()
        self._weight = None
        self.figures = {}           # id -> path, alt, caption, addr, head, token sets
        self.page_figs = {}         # addr -> [id]
        self._scan_figures()
        df = Counter(t for f in self.figures.values() for t in f['t_all'])
        self._idf = {t: math.log(len(self.figures) / n) for t, n in df.items()}
        self.quiz = self._questions()

    # ---- figures -------------------------------------------------------------------------------------------
    def _scan_figures(self):
        for slug in self.kb.SLUGS:
            for ch in self.kb.manifest(slug)['chapters']:
                num = re.match(r'(p\d-)?\d\d', ch['dir']).group(0)
                for n, leaf in enumerate(ch['leaves'], 1):
                    addr = f'{slug}/{num}/{n:02d}'
                    path = os.path.join(self.kb.KB, slug, ch['dir'], leaf['file'])
                    with open(path, encoding='utf-8') as f:
                        lines = f.read().split('\n')
                    head = ''
                    for i, line in enumerate(lines):
                        m = re.match(r'#{1,6}\s+(.*)', line)
                        if m:
                            head = re.sub(r'[*_`]', '', m[1])
                        for m in IMG.finditer(line):
                            src = unquote(m[2])
                            fid = os.path.basename(src)[:8]
                            if fid == LOGO:
                                continue
                            ids = self.page_figs.setdefault(addr, [])
                            if fid not in ids:
                                ids.append(fid)
                            if fid in self.figures:
                                continue
                            cap = self._caption(lines, i)
                            self.figures[fid] = {
                                'path': os.path.normpath(os.path.join(os.path.dirname(path), src)), 'alt': m[1].strip(),
                                'caption': cap[:160], 'addr': addr, 'head': head[:90], 't_cap': set(self.kb.tokens(cap)),
                                't_head': set(self.kb.tokens(head + ' ' + ch['title'])),
                                't_alt': set(self.kb.tokens(m[1]))}
                            around = ' '.join([x for x in lines[max(0, i - 8):i] if x.strip() and not IMG.search(x)][-2:]
                                              + lines[i + 1:self._block_end(lines, i)])
                            f = self.figures[fid]
                            f['t_all'] = f['t_cap'] | f['t_head'] | f['t_alt'] | set(self.kb.tokens(around))

    def related(self, addrs, text, limit=6):
        """Figures of the pages cited in an answer, the closest to its words first."""
        words = set(self.kb.tokens(text))

        def score(f):
            return sum(self._idf.get(w, 0) * (3 if w in f['t_cap'] else 2 if w in f['t_head'] else 1.5 if w in f['t_alt'] else 1)
                       for w in words & f['t_all'])
        ids = list(dict.fromkeys(i for a in addrs for i in self.page_figs.get(a, [])))
        best = sorted(ids, key=lambda i: -score(self.figures[i]))[:limit]
        near = self.beside(addrs, text)
        best = near + [i for i in best if i not in near][:max(0, limit - len(near))]
        return [{'id': i, 'legenda': self.figures[i]['caption'] or self.figures[i]['head'], 'adresa': self.figures[i]['addr'], 'paragraf': i in near} for i in best
                if os.path.isfile(self.figures[i]['path'])]

    def beside(self, addrs, text):
        """Figures next to the paragraphs the answer was written from (used when the model showed none)."""
        known = [a for a in dict.fromkeys(addrs) if a in self.page_figs]
        if not known:
            return []
        with self._lock:
            if self._weight is None:
                self._weight = self.kb.word_weight(self.kb.load())
            figs = [f for a in known for f in self.kb.leaf_figures(a)[1]]
            mass = self._mass
            blocks = [b for b in (set(self.kb.tokens(ADDR.sub(' ', x))) for x in re.split(r'\n\s*\n|\n(?=[-*\d])', text)) if len(b) > 3]
            said, scored = set().union(*blocks), []
            for f in figs:
                names = [set(self.kb.tokens(f['caption'])) - FIG_WORDS, set(self.kb.tokens(f['head']))]
                names = [{t for t in n if not t.isdigit()} for n in names]
                score = 0
                if names[0] and mass(names[0] & said) > 0.6 * mass(names[0]) or len(names[1]) > 1 and names[1] <= said:      # the answer speaks of what it shows
                    score = 0.7
                for par in f['near']:       # an answer is shorter than the course: compare with the smaller of the two
                    t = {x for x in self.kb.tokens(par) if not x.isdigit()}
                    if len(t) > 3:
                        score = max(score, mass(t & said) / mass(t))
                    for b in blocks if len(t) > 3 else ():
                        common = t & b
                        if len(common) > 2:
                            score = max(score, mass(common) / min(mass(t), mass(b)))
                if score >= 0.45:
                    scored.append((score, os.path.basename(f['path'])[:8]))
        return [i for i in dict.fromkeys(i for _, i in sorted(scored, key=lambda x: -x[0])) if i in self.figures][:3]

    def _mass(self, words):
        return sum(self._weight(t) for t in words) or 1e-9

    # ---- source page for the reader ------------------------------------------------------------------------
    def page(self, addr):
        """One page for the side panel: title and markdown with fig: image links and no conversion noise."""
        m = ADDR.fullmatch(addr)
        if not m:
            return None
        try:
            with self._lock:
                path = self.kb.leaf_path(addr)
                course = next(c for c in self.kb.COURSES if c[0] == m[1])[2]
                title = self.kb.leaf_title(addr)
                chapter = self.kb.resolve(addr.rsplit('/', 1)[0])[2]['title']
        except (SystemExit, LookupError, StopIteration, ValueError):
            return None
        with open(path, encoding='utf-8') as f:
            lines = f.read().split('\n')
        out, i = [], 0
        while i < len(lines):
            x = lines[i]
            if IMG.search(x):       # the converter adds a generated English description after each image: skip it
                i = self._block_end(lines, i)
                x = IMG.sub(self._panel_image, x)
            if not (x.startswith('🧭') or x.startswith('> Sursă:')):
                out.append(re.sub(r'(?<!!)\[([^\]]+)\]\((?!https?:|fig:)[^)]*\)', r'\1', x))   # links between files
            i += 1
        return {'adresa': addr, 'titlu': title, 'curs': course, 'capitol': chapter, 'text': '\n'.join(out).strip()}

    # ---- where in a page an answer comes from --------------------------------------------------------------
    def passages(self, addr, answer, most=5):
        """The page, with the blocks it was split into (BLOCKS, as app.js splits it) that the answer was written from.

        A block counts when most of its weighted words are in the answer, or in one paragraph of the answer
        (the shorter of the two counts). `sectiune` = the heading above the first one."""
        p = self.page(addr)
        if not p:
            return None
        blocks = BLOCKS.split(p['text'])
        with self._lock:
            if self._weight is None:
                self._weight = self.kb.word_weight(self.kb.load())
        mass = self._mass

        def words(s):
            return {t for t in self.kb.tokens(s) if not t.isdigit()}
        parts = [b for b in (words(ADDR.sub(' ', x)) for x in re.split(r'\n\s*\n|\n(?=[-*\d])', answer)) if len(b) > 3]
        said = set().union(*parts) if parts else set()
        scored = []
        for i, b in enumerate(blocks):
            if b.lstrip().startswith(('#', '![')) or CAPTION.match(b.strip()):
                continue
            t = words(IMG.sub(' ', b))
            if len(t) < 5:
                continue
            s = mass(t & said) / mass(t)
            for a in parts:
                common = t & a
                if len(common) > 2:
                    s = max(s, mass(common) / min(mass(t), mass(a)))
            scored.append((s, i))
        scored.sort(key=lambda x: (-x[0], x[1]))
        best = sorted([i for s, i in scored if s >= 0.5][:most] or [i for s, i in scored[:1] if s >= 0.35])
        heads = [b.strip().lstrip('#').strip(' *') for b in blocks[:best[0]] if b.lstrip().startswith('#')] if best else []
        section = heads[-1] if heads else ''
        return {**p, 'evidentiate': best, 'sectiune': '' if section == p['titlu'] else section}

    @staticmethod
    def _block_end(lines, i):
        """Last line of an image block: image, description, alt text repeated."""
        alt = IMG.findall(lines[i])[-1][0].strip()
        return next((j for j in range(i + 1, min(i + 60, len(lines))) if alt and lines[j].strip() == alt), i)

    def _caption(self, lines, i):
        for x in lines[i + 1:self._block_end(lines, i) + 6]:
            if IMG.search(x):
                break
            if re.match(r'\W*Fig(ura|\.)?\s*\d', x.strip(), re.I):
                return x.strip(' *_')
        return ''

    @staticmethod
    def _panel_image(m):
        fid = os.path.basename(unquote(m[2]))[:8]
        return '' if fid == LOGO else f'![](fig:{fid})'

    # ---- exam questions ------------------------------------------------------------------------------------
    def _questions(self):
        official = []
        for path in sorted(glob.glob(os.path.join(self.kb.KB, 'chest', '0[1-9]-*', '[0-9]*.md'))):
            with open(path, encoding='utf-8') as f:
                title, _, rest = f.read().partition('\n# ')[2].partition('\n')
            official.append(category(title, parse_questions(rest, '##')))
        barza = []
        with open(os.path.join(self.root, UNOFFICIAL), encoding='utf-8') as f:
            for part in re.split(r'(?m)^## ', f.read())[1:]:
                title, _, rest = part.partition('\n')
                c = category(title, parse_questions(rest, '###'))
                if c['curs'] in self.kb.SLUGS:          # only the subjects that have a course here
                    barza.append(c)
        return [{'id': 'oficiale', 'nume': 'Oficiale din 2021',
                 'nota': 'Chestionare oficiale – Aeroclubul României, Ediția 1, decembrie 2021.', 'categorii': official},
                {'id': 'barza', 'nume': 'Teste de la Aerodrom Barza',
                 'nota': 'Întrebări neoficiale, preluate de pe aerodrombarza.ro. Cheia de răspunsuri nu este verificată.',
                 'categorii': barza}]


def category(title, questions):
    num, _, name = title.strip().partition('. ')
    return {'nr': num, 'nume': name, 'curs': COURSE_OF.get(num), 'intrebari': questions}


def plain(s):
    s = re.sub(r'\$([^$]*)\$', lambda m: m[1].replace('~', ' ').replace('\\', ''), s)      # $60~km/h$
    return re.sub(r'\s+', ' ', s.replace('**', '')).strip()


def parse_questions(text, level):
    out, seen = [], set()
    for block in re.split(rf'(?m)^(?={level} )', text)[1:]:
        lines = block.strip().split('\n')
        m = re.match(r'#+ (N?[\d.]*\d)\.? (.*)', lines[0])
        q = {'nr': m[1], 'text': plain(m[2]), 'detalii': '', 'nota': ''}
        options, extra = [], []
        for x in lines[1:]:
            o = re.match(r'- (?:\*\*)?[a-z]\) (.*)', x)
            s = x.strip()
            if o:
                options.append((plain(re.sub(r'✔.*$', '', o[1])), '✔' in x))
            elif s.startswith('*') and not options:
                q['nota'] = plain(s.partition('⚠')[2])
                q['detalii'] = '' if 'id site' in s else s.partition('⚠')[0].strip('* ·')
            elif s:
                extra.append(plain(s))
        q['text'] = '\n'.join([q['text']] + extra)
        options = [o for o in options if o[1] or o[0].strip(' .;').lower() != 'java']      # artefact of the source web page
        key = (re.sub(r'\W', '', q['text'].lower()), tuple(sorted(re.sub(r'\W', '', o[0].lower()) for o in options)))
        if key in seen:
            continue
        seen.add(key)
        # The official key is always "a": mix the options, the same way every time; "all of the above" stays last.
        random.Random(q['nr'] + q['text']).shuffle(options)
        options.sort(key=lambda o: bool(LAST.match(o[0])) and not re.search(r'\d', o[0]))
        q['variante'] = [o[0] for o in options]
        q['corect'] = next(i for i, o in enumerate(options) if o[1])
        out.append(q)
    return out
