"""Asistent Aeroclubul României: local web server (127.0.0.1, random port and key) and a desktop window that shows it."""
import json
import os
import platform
import queue
import re
import secrets
import shutil
import subprocess
import sys
import threading
import time
import traceback
import unicodedata
import uuid
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

# A program started by double-click has no console, but tools/*.py and libraries expect these streams.
for _name in ('stdout', 'stderr'):
    if getattr(sys, _name) is None:
        setattr(sys, _name, open(os.devnull, 'w', encoding='utf-8'))

NAME = 'Asistent Aeroclubul României'
FROZEN = getattr(sys, 'frozen', False)
HERE = os.path.dirname(os.path.abspath(sys.executable if FROZEN else __file__))
ROOT = os.path.join(HERE if FROZEN else os.path.dirname(HERE), 'cunostinte')
WEB = os.path.join(sys._MEIPASS if FROZEN else HERE, 'web')
RUNTIME = os.environ.get('ASISTENT_RUNTIME') or os.path.join(HERE, 'copilot', 'copilot.exe')
RUNTIME_CODEX = os.environ.get('ASISTENT_CODEX') or os.path.join(HERE, 'codex', 'codex.exe')       # answers with a ChatGPT plan
DATA = os.environ.get('ASISTENT_DATE') or os.path.join(os.environ.get('LOCALAPPDATA', HERE), 'AsistentPPL')
CONVS = os.path.join(DATA, 'conversatii')
BACKUPS = os.path.join(DATA, 'copii-conversatii')        # one zip of all conversations per day, the newest KEEP_BACKUPS
KEEP_BACKUPS = 7
PROVIDERS = ('github', 'chatgpt')         # the subscription that answers; setari.json 'furnizor'
MIME = {'.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8',
        '.woff2': 'font/woff2', '.png': 'image/png', '.ico': 'image/x-icon'}
os.makedirs(CONVS, exist_ok=True)
from journal import Journal  # noqa: E402

log = Journal(DATA)         # log('eveniment', camp=...) or log('text'): docs/backend/journal.md
ADDRESS = re.compile(r'\b(?:cga|com|la|met|nav|po|ppz|pu|pz|savannah|ulm|chest)/(?:p\d-)?\d\d/\d\d\b')


def desktop():
    """The user's Desktop, also when OneDrive moved it."""
    try:
        import ctypes
        from ctypes import wintypes
        buf = ctypes.create_unicode_buffer(wintypes.MAX_PATH)
        if ctypes.windll.shell32.SHGetFolderPathW(None, 0x10, None, 0, buf) == 0 and os.path.isdir(buf.value):
            return buf.value
    except (OSError, AttributeError, ImportError):
        pass
    return os.path.join(os.path.expanduser('~'), 'Desktop')


def open_url(url):
    if re.match(r'https://', url or ''):
        os.startfile(url)


# ---- storage -----------------------------------------------------------------------------------------------
write_lock = threading.Lock()


def save_json(path, data):
    """Atomic: the old file stays whole until the new one is completely on disk (a crash or a power cut loses at most the
    last change, never the file)."""
    with write_lock:
        with open(path + '.tmp', 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(path + '.tmp', path)


def load_json(path, default=None):
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def conv_path(cid):
    if not re.fullmatch(r'[0-9a-f]{32}', cid or ''):
        raise ValueError('id')
    return os.path.join(CONVS, cid + '.json')


def load_conv(path):
    """A saved conversation, or None if there is none. A file that cannot be read is never overwritten: it is moved aside
    (<id>.json.deteriorat-<time>) for the developer and journaled."""
    if not os.path.exists(path):
        return None
    c = load_json(path)
    if isinstance(c, dict) and isinstance(c.get('mesaje'), list):
        return c
    aside = f"{path}.deteriorat-{time.strftime('%Y%m%d-%H%M%S')}"
    try:
        with write_lock:
            os.replace(path, aside)
    except OSError:
        pass
    log('conversatie_deteriorata', fisier=os.path.basename(path), mutat=os.path.basename(aside))
    return None


def backup_conversations(today=None):
    """Once a day, at start: all conversations in one zip in BACKUPS; the newest KEEP_BACKUPS stay."""
    today = today or time.strftime('%Y%m%d')
    target = os.path.join(BACKUPS, f'conversatii-{today}.zip')
    files = [f for f in os.listdir(CONVS) if f.endswith('.json')]
    if os.path.exists(target) or not files:
        return None
    os.makedirs(BACKUPS, exist_ok=True)
    with zipfile.ZipFile(target + '.tmp', 'w', zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(os.path.join(CONVS, f), f)
    os.replace(target + '.tmp', target)
    for old in sorted(f for f in os.listdir(BACKUPS) if re.fullmatch(r'conversatii-\d{8}\.zip', f))[:-KEEP_BACKUPS]:
        os.remove(os.path.join(BACKUPS, old))
    return target


def fold(text):
    """Lower case without diacritics: "Presiune" and "presiune", "ș" and "s" are found alike."""
    return ''.join(c for c in unicodedata.normalize('NFD', text.lower()) if not unicodedata.combining(c))


def fragment(text, words, width=90):
    """A short piece of the text around the first word searched for, shown under the title in the list."""
    plain = re.sub(r'!\[[^\]]*\]\([^)]*\)|[#*_`>|$\\]|\s+', ' ', text)
    plain = re.sub(r' +', ' ', plain)
    folded = fold(plain)
    at = min((folded.find(w) for w in words if w in folded), default=0)
    start = max(0, at - width // 3)
    return ('…' if start else '') + plain[start:start + width].strip() + ('…' if start + width < len(plain) else '')


def settings():
    preset = load_json(os.path.join(HERE, 'config.json'), {}) or {}
    s = {'model': 'auto', 'model_chatgpt': 'gpt-6-luna', 'tema': 'light', 'furnizor': 'github', 'gazda': preset.get('gazda', ''),
         'gazda_fixa': bool(preset.get('gazda')), **(load_json(os.path.join(DATA, 'setari.json'), {}) or {}),
         **({'gazda': preset['gazda']} if preset.get('gazda') else {})}
    if s['furnizor'] not in PROVIDERS:
        s['furnizor'] = 'github'
    return s


def set_settings(**kw):
    s = load_json(os.path.join(DATA, 'setari.json'), {}) or {}
    s.update(kw)
    save_json(os.path.join(DATA, 'setari.json'), s)


# ---- application -------------------------------------------------------------------------------------------
class App:
    def __init__(self):
        self.key = secrets.token_urlsafe(24)
        self.ready = threading.Event()
        self.fatal = None
        self.agent = self.codex = self.account = self.chatgpt = self.k = self.library = None
        self.running = {}           # conversation id -> threading.Event (stop)
        self.kb = {}                # result of check_kb, for the journal
        self.window = None          # how the window was shown
        self._seen = {}             # last journaled state of sign-in and account: only changes are written
        self._ui_errors = 0
        log('pornire', program=os.path.basename(HERE) if FROZEN else 'sursa', impachetat=FROZEN, windows=platform.platform(),
            argumente=sys.argv[1:], folder_cursuri=ROOT, folder_date=DATA)
        threading.Thread(target=self._load, daemon=True).start()

    def _load(self):
        try:
            from agent import Agent
            from auth import Account
            from codex_account import CodexAccount
            from codex_agent import CodexAgent
            from knowledge import Knowledge
            from library import Library
            self.k = Knowledge(ROOT)
            self.library = Library(self.k, os.path.join(DATA, 'cursuri.json'), load_json, save_json)      # the Cursuri tab
            ambient = '--cont-local' in sys.argv
            self.account = Account(ROOT, DATA, RUNTIME, ambient, log)     # authentication: GitHub Copilot
            self.chatgpt = CodexAccount(ROOT, DATA, RUNTIME_CODEX, ambient, log)   # authentication: ChatGPT plan (Codex CLI)
            self.agent = Agent(ROOT, DATA, RUNTIME, ambient, log)         # questions, GitHub Copilot
            self.codex = CodexAgent(ROOT, DATA, RUNTIME_CODEX, ambient, log)       # questions, ChatGPT plan
            self.ready.set()
            log('pornit')
            try:
                made = backup_conversations()
                if made:
                    log('copie_conversatii', fisier=os.path.basename(made))
            except Exception as e:
                log('copie_conversatii_esuata', eroare=f'{type(e).__name__}: {e}')
            self.check_kb()
        except Exception:
            self.fatal = traceback.format_exc()
            log('pornire_esuata', traceback=self.fatal)

    def check_kb(self):
        """Is everything the assistant needs in place? Runs the course search once, as the assistant would: the result says
        whether the Markdown files can be read, and the search index is ready before the first question."""
        py = os.path.join(HERE, 'python', 'python.exe') if FROZEN else sys.executable
        size = lambda *p: os.path.getsize(os.path.join(ROOT, *p)) if os.path.isfile(os.path.join(ROOT, *p)) else None  # noqa: E731
        info = {'agents_md': size('AGENTS.md'), 'index_md': size('INDEX.md'), 'kb_py': size('tools', 'kb.py'),
                'fisiere_md_kb': sum(f.endswith('.md') for _, _, fs in os.walk(os.path.join(ROOT, 'kb')) for f in fs),
                'python': os.path.isfile(py), 'copilot_exe': os.path.isfile(RUNTIME), 'codex_exe': os.path.isfile(RUNTIME_CODEX)}
        start = time.monotonic()
        try:
            r = subprocess.run([py, 'tools/kb.py', 'ask', 'presiunea QNH', '-c', 'met'], cwd=ROOT, capture_output=True, timeout=180,
                               stdin=subprocess.DEVNULL, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
            out = r.stdout.decode('utf-8', 'replace')
            info.update(cautare_cod=r.returncode, cautare_caractere=len(out), cautare_gaseste=bool(ADDRESS.search(out)),
                        **({'cautare_stderr': r.stderr.decode('utf-8', 'replace')[-1200:]} if r.returncode or not out.strip() else {}))
        except Exception as e:
            info.update(cautare_cod=None, cautare_eroare=f'{type(e).__name__}: {e}')
        info['ok'] = bool(info['agents_md'] and info['fisiere_md_kb'] and info.get('cautare_gaseste'))
        info['ms'] = int((time.monotonic() - start) * 1000)
        self.kb = info
        log('verificare_cursuri', **info)

    def state(self):
        """Everything that describes this installation now; the head of an exported report."""
        out = {'program': os.path.basename(HERE) if FROZEN else 'sursa', 'windows': platform.platform(), 'setari': settings(),
               'fereastra': self.window, 'cursuri': self.kb, 'pornit': self.ready.is_set(), 'eroare_pornire': self.fatal,
               'raspunsuri_in_lucru': len(self.running)}
        try:
            out['spatiu_liber_mb'] = shutil.disk_usage(DATA).free // 2 ** 20
            out['conversatii'] = len(os.listdir(CONVS))
        except OSError:
            pass
        for name, a in (('github', self.account), ('chatgpt', self.chatgpt)):
            try:
                out['cont_' + name] = a.call(a.status(), 20) if a else None
                out['conectare_' + name] = a.login if a else None
            except Exception as e:
                out['cont_' + name] = f'{type(e).__name__}: {e}'
        return out

    def note(self, key, ev, **fields):
        """Journal an event only when it differs from the last one with this key (the page asks every second)."""
        if self._seen.get(key) != fields:
            self._seen[key] = fields
            log(ev, **fields)

    def active(self):
        """The account object of the chosen subscription."""
        return self.chatgpt if settings()['furnizor'] == 'chatgpt' else self.account

    # Each api_* method receives (handler, body) and returns a JSON-able value.
    def api_stare(self, h, b):
        if self.fatal:
            return {'pornit': False, 'eroare': 'Aplicația nu a putut porni.', 'detalii': self.fatal[-600:]}
        if not self.ready.is_set():
            return {'pornit': False}
        try:
            s, a = settings(), self.active()
            account = a.call(a.status(), 90)
            if s['furnizor'] == 'github' and s['gazda_fixa'] and account['gazda'] != s['gazda']:      # this build accepts only the company's address
                account['conectat'] = False
            self.note('cont', 'cont', furnizor=s['furnizor'], **account)
            return {'pornit': True, **account, 'setari': s, 'cadere': bool(log.previous)}
        except Exception as e:
            log('cont_eroare', furnizor=settings()['furnizor'], eroare=f'{type(e).__name__}: {e}', traceback=traceback.format_exc())
            name = 'ChatGPT (Codex)' if settings()['furnizor'] == 'chatgpt' else 'GitHub Copilot'
            return {'pornit': False, 'eroare': f'Componenta {name} nu a pornit.', 'detalii': str(e)[:600], 'cadere': bool(log.previous)}

    def api_modele(self, h, b):
        a = self.active()
        return a.call(a.models(), 60)

    def api_consum(self, h, b):
        """How much of the ChatGPT plan's Codex limits is used (no question, no tokens); {} with GitHub Copilot."""
        if settings()['furnizor'] != 'chatgpt':
            return {}
        u = self.chatgpt.call(self.chatgpt.usage(bool(b.get('nou'))), 60)
        if u:
            self.note('consum', 'consum', plan=u['plan'], blocat=u['blocat'], **{w['fel']: w['procent'] for w in u['ferestre']})
        return u or {}

    def api_setari(self, h, b):
        new = {**{k: str(b[k])[:100] for k in ('model', 'model_chatgpt', 'tema') if k in b},
               **({'furnizor': b['furnizor']} if b.get('furnizor') in PROVIDERS else {}),
               **({'consum_vazut': [str(x)[:60] for x in b['consum_vazut']][-8:]} if isinstance(b.get('consum_vazut'), list) else {})}
        set_settings(**new)
        log('setari', **new)
        return settings()

    def api_conectare(self, h, b):
        provider = 'chatgpt' if b.get('furnizor') == 'chatgpt' else 'github'
        set_settings(furnizor=provider)
        log('conectare', furnizor=provider, metoda=b.get('metoda'), gazda=b.get('gazda'))
        if provider == 'chatgpt':
            self.chatgpt.call(self.chatgpt.begin_login('', '', open_url), 30)
            return self.chatgpt.login
        host = re.sub(r'^https?://', '', str(b.get('gazda') or 'github.com').strip().lower()).split('/')[0]
        if host != 'github.com' and not re.fullmatch(r'[a-z0-9-]+\.ghe\.com', host):
            return {'stare': 'eroare', 'mesaj': 'Adresa trebuie să fie de forma „firma.ghe.com”.'}
        if not settings()['gazda_fixa']:
            set_settings(gazda='' if host == 'github.com' else host)
        self.account.call(self.account.begin_login(host, b.get('metoda'), open_url), 30)
        return self.account.login

    def api_conectare_stare(self, h, b):
        login = self.active().login
        self.note('conectare', 'conectare_stare', furnizor=settings()['furnizor'],
                  **{k: v for k, v in login.items() if k not in ('url', 'cod')})
        return login

    def api_conectare_acord(self, h, b):
        self.account.answer_consent(bool(b.get('da')))
        return {}

    def api_conectare_anulare(self, h, b):
        a = self.active()
        a.call(a.cancel_login(), 30)
        return {}

    def api_deschide(self, h, b):
        url = self.active().login.get('url')      # only the sign-in page announced by GitHub or OpenAI
        if url:
            open_url(url)
        return {}

    def api_deconectare(self, h, b):
        a = self.active()
        log('deconectare', furnizor=settings()['furnizor'])
        a.call(a.logout(), 120)
        return {}

    def api_jurnal(self, h, b):
        """An error seen by the page itself (a script error, a request that failed)."""
        self._ui_errors += 1
        if self._ui_errors <= 40:
            log('pagina_eroare', mesaj=str(b.get('mesaj', ''))[:1500], unde=str(b.get('unde', ''))[:300])
        return {}

    def api_cadere_vazuta(self, h, b):
        """The notice about the last run's crash was answered (report saved or dismissed)."""
        log.previous = None
        return {}

    def api_jurnal_folder(self, h, b):
        """Shows the journal folder in Explorer: the files themselves, for whoever maintains the app."""
        if '--server' not in sys.argv and not os.environ.get('ASISTENT_EXPORT'):
            subprocess.Popen(['explorer', log.folder])
        return {'folder': log.folder}

    def api_jurnal_export(self, h, b):
        """Writes the report on the Desktop and shows it in Explorer; the page can also copy the text."""
        text = log.export(self.state())
        name = time.strftime('Asistent-jurnal-%Y%m%d-%H%M%S.txt')
        for folder, label in ((os.environ.get('ASISTENT_EXPORT') or desktop(), 'Desktop'), (DATA, DATA)):
            try:
                path = os.path.join(folder, name)
                with open(path, 'w', encoding='utf-8', newline='\n') as f:
                    f.write(text)
                break
            except OSError as e:
                log('export_esuat', folder=folder, eroare=str(e))
        else:
            return {'text': text}
        if '--server' not in sys.argv and not os.environ.get('ASISTENT_EXPORT'):
            subprocess.Popen(['explorer', '/select,', path])
        return {'fisier': path, 'nume': name, 'folder': label, 'text': text}

    def api_conversatii(self, h, b):
        """All conversations, newest first. With `text`: only those whose title or messages contain every word of it
        (case and diacritics ignored); `fragment` = the words in context when they are not all in the title."""
        words = fold(str(b.get('text') or '')).split()[:12]
        out = []
        for f in os.listdir(CONVS):
            if not f.endswith('.json'):
                continue
            c = load_json(os.path.join(CONVS, f))
            if not isinstance(c, dict):
                self.note('conv-' + f, 'conversatie_ilizibila', fisier=f)
                continue
            if not c.get('mesaje'):
                continue
            item = {k: c.get(k) for k in ('id', 'titlu', 'data')}
            if words:
                title = fold(c.get('titlu') or '')
                body = '\n'.join(str(m.get('text', '')) for m in c['mesaje'] if isinstance(m, dict))
                folded = title + '\n' + fold(body)
                if not all(w in folded for w in words):
                    continue
                if not all(w in title for w in words):
                    item['fragment'] = fragment(body, words)
            out.append(item)
        return sorted(out, key=lambda c: -(c['data'] or 0))

    def api_conversatie(self, h, b):
        c = load_json(conv_path(b.get('id')), {})
        return {**c, 'lucru': c.get('id') in self.running}

    def api_redenumire(self, h, b):
        c = load_json(conv_path(b.get('id')))
        if c and str(b.get('titlu', '')).strip():
            c['titlu'] = str(b['titlu']).strip()[:80]
            save_json(conv_path(c['id']), c)
        return {}

    def api_stergere(self, h, b):
        path = conv_path(b.get('id'))
        c = load_json(path)
        if c:
            if c['id'] in self.running:
                self.running[c['id']].set()
            os.remove(path)
            self.account.call(self.account.forget_session(c['sesiune']), 30)
            self.chatgpt.call(self.chatgpt.forget_session(c.get('sesiune_codex')), 30)
        return {}

    def api_pagina(self, h, b):
        addr, text = str(b.get('adresa', '')), str(b.get('text', ''))[:12000]
        return (self.k.passages(addr, text) if text else self.k.page(addr)) or {}

    def api_surse(self, h, b):
        """The course pages an answer cites, named for people: course, chapter, page, section."""
        out = []
        for a in [str(a) for a in b.get('adrese') or []][:8]:
            p = self.k.passages(a, str(b.get('text', ''))[:12000])
            if p and not a.startswith('chest/'):
                out.append({x: p[x] for x in ('adresa', 'curs', 'capitol', 'titlu', 'sectiune', 'evidentiate')})
        return out

    def api_figuri(self, h, b):
        return self.k.related([str(a) for a in b.get('adrese') or []][:12], str(b.get('text', ''))[:8000])

    def api_chestionar(self, h, b):
        return self.k.quiz

    def api_cursuri(self, h, b):
        return {'cursuri': self.library.courses, 'stare': self.library.state()}

    def api_curs_stare(self, h, b):
        return self.library.update(b)

    def api_curs_cauta(self, h, b):
        return self.library.search(str(b.get('text', ''))[:200], b.get('curs'))

    def api_insemnare(self, h, b):
        return self.library.put_mark(b)

    def api_insemnare_stergere(self, h, b):
        return self.library.drop_mark(b.get('id'))

    def api_opreste(self, h, b):
        ev = self.running.get(b.get('id'))
        if ev:
            ev.set()
        return {}

    def chat(self, h, b):
        """Streams JSON lines."""
        question = str(b.get('text', '')).strip()[:12000]
        cid = b.get('id') or uuid.uuid4().hex
        path = conv_path(cid)
        conv = load_conv(path) or {'id': cid, 'titlu': re.sub(r'\s+', ' ', question)[:60], 'sesiune': str(uuid.uuid4()),
                                   'mesaje': []}
        if not question or cid in self.running:
            return h.reply(409, {'eroare': 'ocupat'})
        stop = self.running[cid] = threading.Event()
        q = queue.Queue()
        try:
            if b.get('repeta') and conv['mesaje'] and conv['mesaje'][-1]['rol'] == 'user':
                conv['mesaje'].pop()
            conv['mesaje'].append({'rol': 'user', 'text': question})
            conv['data'] = time.time()
            s = settings()
            provider = s['furnizor']
            if conv.get('furnizor', 'github') != provider:      # a CLI session belongs to one CLI; with_history gives the text back
                conv['sesiune'] = str(uuid.uuid4())
                conv.pop('sesiune_codex', None)
            conv['furnizor'] = provider
            save_json(path, conv)
            gpt = provider == 'chatgpt'
            model = s['model_chatgpt'] if gpt else s['model']
            started = time.monotonic()
            log('intrebare', conv=cid[:8], furnizor=provider, model=model, caractere=len(question), text=question[:300],
                mesaje=len(conv['mesaje']), repeta=bool(b.get('repeta')))

            def run():
                ms = lambda: int((time.monotonic() - started) * 1000)  # noqa: E731
                try:
                    answer = (self.codex if gpt else self.agent).chat(conv, question, model, q.put, stop)
                    log('raspuns', conv=cid[:8], ms=ms(), caractere=len(answer), oprit=stop.is_set(),
                        surse=sorted(set(ADDRESS.findall(answer)))[:12], figuri=answer.count('_img.jpg'))
                    q.put({'t': 'gata', 'v': answer, 'oprit': stop.is_set()})
                except Exception as e:
                    from copilot_runtime import chatgpt_kind, friendly, kind
                    log('eroare', conv=cid[:8], ms=ms(), furnizor=provider, fel=(chatgpt_kind if gpt else kind)(e),
                        mesaj=friendly(e, provider), detalii=str(e), traceback=traceback.format_exc())
                    q.put({'t': 'eroare', 'v': friendly(e, provider), 'detalii': str(e)[:600]})
            threading.Thread(target=run, daemon=True).start()
            h.send_response(200)
            h.send_header('Content-Type', 'application/x-ndjson; charset=utf-8')
            h.send_header('Cache-Control', 'no-store')
            h.end_headers()
            alive = True

            def send(ev):
                nonlocal alive
                if alive:
                    try:
                        h.wfile.write((json.dumps(ev, ensure_ascii=False) + '\n').encode())
                        h.wfile.flush()
                    except OSError:
                        alive = False       # window reloaded: finish and save the answer anyway
            send({'t': 'id', 'id': cid, 'titlu': conv['titlu']})
            while True:
                ev = q.get()
                if ev['t'] == 'gata' and os.path.exists(path):
                    if ev['v']:
                        conv['mesaje'].append({'rol': 'assistant', 'text': ev['v']})
                    conv['titlu'] = (load_json(path) or conv)['titlu']      # may have been renamed meanwhile
                    save_json(path, conv)
                elif ev['t'] == 'eroare' and conv.get('sesiune_codex') and os.path.exists(path):
                    save_json(path, conv)       # keeps the Codex session the failed turn opened
                send(ev)
                if ev['t'] in ('gata', 'eroare'):
                    break
        finally:
            self.running.pop(cid, None)


class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.0'
    app = None

    def log_message(self, *a):
        pass

    def reply(self, code, data, mime='application/json; charset=utf-8', cache='no-store', headers=()):
        raw = data if isinstance(data, bytes) else json.dumps(data, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(raw)))
        self.send_header('Cache-Control', cache)
        self.send_header('X-Content-Type-Options', 'nosniff')
        for k, v in headers:
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(raw)

    def allowed(self):
        """Only our own window: exact host, and the key as cookie (set by the first page load)."""
        port = self.server.server_address[1]
        cookie = re.search(rf'(?:^|;\s*)cheie{port}=([^;]+)', self.headers.get('Cookie', ''))
        return (self.headers.get('Host') == f'127.0.0.1:{port}' and cookie is not None
                and secrets.compare_digest(cookie[1], self.app.key))

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == '/' and self.headers.get('Host') == f'127.0.0.1:{self.server.server_address[1]}':
            key = (parse_qs(u.query).get('k') or [''])[0]
            if self.allowed() or secrets.compare_digest(key, self.app.key):
                with open(os.path.join(WEB, 'index.html'), 'rb') as f:
                    return self.reply(200, f.read(), MIME['.html'], headers=[
                        ('Set-Cookie', f'cheie{self.server.server_address[1]}={self.app.key}; Path=/; HttpOnly; SameSite=Strict'),
                        ('Referrer-Policy', 'no-referrer'),
                        ('Content-Security-Policy', "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
                                                    "frame-ancestors 'none'; base-uri 'none'; form-action 'none'")])
        if not self.allowed():
            return self.reply(403, {})
        m = re.fullmatch(r'/fig/([0-9a-f]{8})', u.path)
        if m:
            f = self.app.k.figures.get(m[1]) if self.app.k else None
            if not f:
                return self.reply(404, {})
            with open(f['path'], 'rb') as h:
                return self.reply(200, h.read(), 'image/jpeg', 'max-age=86400')
        path = os.path.normpath(os.path.join(WEB, u.path.lstrip('/')))
        ext = os.path.splitext(path)[1]
        if path.startswith(WEB + os.sep) and ext in MIME and os.path.isfile(path):
            with open(path, 'rb') as f:
                return self.reply(200, f.read(), MIME[ext])
        self.reply(404, {})

    def do_POST(self):
        if not self.allowed() or self.headers.get('Content-Type', '').split(';')[0] != 'application/json':
            return self.reply(403, {})
        try:
            n = int(self.headers.get('Content-Length') or 0)
            body = json.loads(self.rfile.read(min(n, 200_000)) or b'{}')
            name = urlparse(self.path).path.removeprefix('/api/')
            if name != 'stare' and not self.app.ready.is_set():
                return self.reply(503, {'eroare': 'Aplicația pornește.'})
            if name == 'chat':
                return self.app.chat(self, body)
            fn = getattr(self.app, 'api_' + name, None) if re.fullmatch(r'[a-z_]+', name) else None
            return self.reply(200, fn(self, body)) if fn else self.reply(404, {})
        except (ConnectionError, OSError) as e:
            log('cerere_intrerupta', cale=self.path, eroare=f'{type(e).__name__}: {e}')
        except Exception as e:
            log('cerere_esuata', cale=self.path, eroare=f'{type(e).__name__}: {e}', traceback=traceback.format_exc())
            from copilot_runtime import friendly
            self.reply(500, {'eroare': friendly(e, settings()['furnizor']), 'detalii': str(e)[:600]})


def find_edge():
    for base in ('ProgramFiles(x86)', 'ProgramFiles', 'LOCALAPPDATA'):
        p = os.path.join(os.environ.get(base, ''), 'Microsoft', 'Edge', 'Application', 'msedge.exe')
        if os.path.isfile(p):
            return p
    return shutil.which('msedge')


def has_webview2():
    """Without this check the window library would silently use the Internet Explorer engine, which cannot show the page."""
    if os.environ.get('ASISTENT_FARA_WEBVIEW2'):        # tests
        return False
    import winreg
    key = r'Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}'
    for root, path in ((winreg.HKEY_LOCAL_MACHINE, os.path.join('SOFTWARE', 'WOW6432Node', key)),
                       (winreg.HKEY_LOCAL_MACHINE, os.path.join('SOFTWARE', key)),
                       (winreg.HKEY_CURRENT_USER, os.path.join('SOFTWARE', key))):
        try:
            with winreg.OpenKey(root, path) as k:
                if int(winreg.QueryValueEx(k, 'pv')[0].split('.')[0]) >= 100:
                    return True
        except (OSError, ValueError, AttributeError):
            pass
    return False


def already_running():
    """One window per data folder: a second start shows the open window and ends."""
    import ctypes
    import hashlib
    k32, u32 = ctypes.WinDLL('kernel32', use_last_error=True), ctypes.windll.user32
    k32.CreateMutexW.restype = u32.FindWindowW.restype = ctypes.c_void_p
    k32.CloseHandle.argtypes = u32.IsIconic.argtypes = u32.SetForegroundWindow.argtypes = [ctypes.c_void_p]
    u32.ShowWindow.argtypes = [ctypes.c_void_p, ctypes.c_int]
    name = 'Local\\AsistentAeroclub-' + hashlib.sha1(os.path.normcase(os.path.abspath(DATA)).encode()).hexdigest()
    for _ in range(40):         # the other one may be closing or still starting
        handle = k32.CreateMutexW(None, False, name)
        if ctypes.get_last_error() != 183:      # ERROR_ALREADY_EXISTS
            return False                        # the handle stays open until this program ends
        k32.CloseHandle(handle)
        window = u32.FindWindowW(None, NAME)
        if window:
            if u32.IsIconic(window):
                u32.ShowWindow(window, 9)
            u32.SetForegroundWindow(window)
            return True
        time.sleep(0.5)
    return False


def show_window(url):
    """Native window (WebView2); if that is not possible on this computer, Edge in app mode."""
    profile = os.path.join(DATA, 'fereastra')
    port = os.environ.get('ASISTENT_DEPANARE', '')      # tests look inside the window through this port
    try:
        if not has_webview2():
            raise RuntimeError('WebView2 lipsește')
        import webview
        webview.settings['OPEN_EXTERNAL_LINKS_IN_BROWSER'] = True
        webview.settings['ALLOW_FILE_URLS'] = False
        if port.isdigit():
            webview.settings['REMOTE_DEBUGGING_PORT'] = int(port)
        webview.create_window(NAME, url, width=1240, height=820, min_size=(420, 520), text_select=True)
        Handler.app.window = 'webview2'
        log('fereastra', fel='webview2')
        webview.start(gui='edgechromium', private_mode=False, storage_path=profile,
                      localization={'global.quitConfirmation': 'Închideți aplicația?'})
        return
    except Exception:
        log('fereastra_esuata', fel='webview2', traceback=traceback.format_exc())
    edge = find_edge()
    Handler.app.window = 'edge' if edge else 'browser'
    log('fereastra', fel=Handler.app.window)
    if edge:
        subprocess.run([edge, f'--app={url}', f'--user-data-dir={profile}-edge', '--no-first-run',
                        '--no-default-browser-check', '--window-size=1240,820',
                        *([f'--remote-debugging-port={port}'] if port.isdigit() else [])])
        return
    import webbrowser
    webbrowser.open(url)
    threading.Event().wait()


def main():
    if '--server' not in sys.argv and already_running():
        return
    log.start_run(program=os.path.basename(HERE) if FROZEN else 'sursa')
    app = Handler.app = App()
    port = int(os.environ.get('ASISTENT_PORT') or 0)
    server = ThreadingHTTPServer(('127.0.0.1', port), Handler)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{server.server_address[1]}/?k={app.key}'
    if '--server' in sys.argv:      # development and tests: no window
        print(url, flush=True)
        with open(os.path.join(DATA, 'url.txt'), 'w') as f:     # the packaged program has no console
            f.write(url)
        try:
            threading.Event().wait()
        except KeyboardInterrupt:
            pass
    else:
        show_window(url)
    log('inchidere')
    if app.agent:
        app.agent.kill_all()
        app.codex.kill_all()
        try:
            app.account.call(app.account.restart(), 20)
        except Exception:
            pass
    log.end_run()
    os._exit(0)


if __name__ == '__main__':
    main()
