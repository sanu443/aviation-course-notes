"""The Cursuri tab: contents of the courses, search in their text, and what the reader saved (place, pages read, bookmarks, highlights).

No model is involved. Everything the reader saves is one file, cursuri.json, in the data folder of the app.
"""
import re
import threading
import time
import unicodedata
import uuid

COLOURS = ('galben', 'verde', 'albastru', 'roz')
HIDDEN = ('chest', 'ulm')   # the questions have their own tab; ulm is exam notes, not a course
SIZES = range(13, 25)       # text size, px


def flat(s):
    """Lower case without diacritics, the same length as s (so that positions match)."""
    return ''.join((unicodedata.normalize('NFD', c.lower()) or ' ')[0] for c in s)


def plain_text(md):
    md = re.sub(r'!\[[^\]]*\]\([^)]*\)|<[^>]+>', ' ', md)
    return re.sub(r'\s+', ' ', re.sub(r'[#*_`|$]+', ' ', md)).strip()


def number(x, top):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and 0 <= x < top


class Library:
    def __init__(self, knowledge, path, load, save):
        self.k, self.path, self._load, self._save = knowledge, path, load, save
        self._lock = threading.RLock()
        self._texts = None
        self.courses = self._contents()
        self.addresses = {p['adresa'] for c in self.courses for ch in c['capitole'] for p in ch['pagini']}

    def _contents(self):
        out = []
        for slug, _, name, *_ in self.k.kb.COURSES:
            if slug in HIDDEN:
                continue
            chapters = []
            for ch in self.k.kb.manifest(slug)['chapters']:
                num = re.match(r'(p\d-)?\d\d', ch['dir']).group(0)
                chapters.append({
                    'titlu': ch['title'] if ch['number'] else 'Introducere și cuprins', 'intro': not ch['number'],
                    'parte': int(num[1]) if num[0] == 'p' else 0,
                    'pagini': [{'adresa': f'{slug}/{num}/{i:02d}', 'titlu': leaf['title']} for i, leaf in enumerate(ch['leaves'], 1)]})
            if len({c['parte'] for c in chapters if not c['intro']}) < 2:         # one part only: no need to name it
                for c in chapters:
                    c['parte'] = 0
            out.append({'id': slug, 'nume': name, 'capitole': chapters})
        return out

    # ---- what the reader saved -----------------------------------------------------------------------------
    def state(self):
        """The saved file, made safe: a damaged or older file never breaks the tab."""
        raw = self._load(self.path, {})
        raw = raw if isinstance(raw, dict) else {}
        s = {'ultim': raw.get('ultim'), 'marime': raw.get('marime') if raw.get('marime') in SIZES else 17, 'cursuri': {}}
        saved = raw.get('cursuri') if isinstance(raw.get('cursuri'), dict) else {}
        for c in self.courses:
            x = saved.get(c['id'])
            if isinstance(x, dict):
                s['cursuri'][c['id']] = {
                    'pagina': x.get('pagina') if self._known(x.get('pagina')) else None,
                    'pozitie': x['pozitie'] if number(x.get('pozitie'), 1e6) else 0,
                    'citite': [a for a in self._list(x, 'citite') if self._known(a)]}
        if s['ultim'] not in [c['id'] for c in self.courses]:
            s['ultim'] = None
        s['semne'] = [a for a in self._list(raw, 'semne') if self._known(a)]
        s['insemnari'] = [m for m in (self._mark(x) for x in self._list(raw, 'insemnari')) if m]
        return s

    def _known(self, addr):
        return isinstance(addr, str) and addr in self.addresses

    @staticmethod
    def _list(d, key):
        return d[key] if isinstance(d.get(key), list) else []

    def _mark(self, x):
        """One highlight: page, positions in its shown text, the words themselves, colour, note. None if unusable."""
        if not isinstance(x, dict) or not self._known(x.get('adresa')):
            return None
        a, b = x.get('inceput'), x.get('sfarsit')
        if not (type(a) is int and type(b) is int and 0 <= a < b < 10**7):
            return None
        return {'id': x['id'] if re.fullmatch('[0-9a-f]{32}', str(x.get('id'))) else uuid.uuid4().hex, 'adresa': x['adresa'],
                'inceput': a, 'sfarsit': b, 'text': str(x.get('text', ''))[:20000],
                'culoare': x['culoare'] if x.get('culoare') in COLOURS else COLOURS[0], 'nota': str(x.get('nota') or '')[:4000],
                'data': x['data'] if number(x.get('data'), 1e11) else time.time()}

    def update(self, b):
        """Any of: pagina + pozitie (the place), citita {adresa, da}, semn {adresa, da}, marime."""
        with self._lock:
            s = self.state()

            def course(addr):
                return s['cursuri'].setdefault(addr.split('/')[0], {'pagina': None, 'pozitie': 0, 'citite': []})

            def toggle(items, addr, on):
                if on and addr not in items:
                    items.append(addr)
                elif not on and addr in items:
                    items.remove(addr)
            if self._known(b.get('pagina')):
                course(b['pagina']).update(pagina=b['pagina'], pozitie=b['pozitie'] if number(b.get('pozitie'), 1e6) else 0)
                s['ultim'] = b['pagina'].split('/')[0]
            for key in ('citita', 'semn'):
                x = b.get(key)
                if isinstance(x, dict) and self._known(x.get('adresa')):
                    toggle(course(x['adresa'])['citite'] if key == 'citita' else s['semne'], x['adresa'], bool(x.get('da')))
            if b.get('marime') in SIZES:
                s['marime'] = b['marime']
            self._save(self.path, s)
        return {}

    def put_mark(self, x):
        """Adds a highlight, or replaces the one with the same id."""
        with self._lock:
            m, s = self._mark(x), self.state()
            if not m:
                return {}
            s['insemnari'] = [y for y in s['insemnari'] if y['id'] != m['id']] + [m]
            self._save(self.path, s)
            return m

    def drop_mark(self, mid):
        with self._lock:
            s = self.state()
            s['insemnari'] = [y for y in s['insemnari'] if y['id'] != mid]
            self._save(self.path, s)
        return {}

    # ---- search --------------------------------------------------------------------------------------------
    def search(self, query, course=None, limit=60):
        """Pages that contain every word; the exact phrase and words in the title first."""
        phrase = re.sub(r'\s+', ' ', flat(query)).strip()
        words = phrase.split()
        if len(phrase) < 2:
            return []
        with self._lock:
            if self._texts is None:
                texts = []
                for c in self.courses:
                    for ch in c['capitole']:
                        for p in ch['pagini']:
                            text = plain_text(self.k.page(p['adresa'])['text'])
                            texts.append((p['adresa'], p['titlu'], ch['intro'], text, flat(text)))
                self._texts = texts
        hits = []
        for addr, title, intro, text, low in self._texts:
            if course and addr.split('/')[0] != course or not all(w in low for w in words):
                continue
            exact = low.count(phrase)
            score = (exact > 0) * 3 + min(exact, 5) * 0.3 + 2 * all(w in flat(title) for w in words) - 4 * intro
            at = low.find(phrase) if exact else min(low.find(w) for w in words)
            start = max(0, at - 70)
            start = text.rfind(' ', 0, start) + 1 if start else 0
            piece = text[start:at + 150]
            hits.append((score, {'adresa': addr, 'titlu': title,
                                 'fragment': ('… ' if start else '') + piece + (' …' if at + 150 < len(text) else '')}))
        return [h for _, h in sorted(hits, key=lambda x: -x[0])[:limit]]
