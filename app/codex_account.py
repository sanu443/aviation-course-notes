"""Authentication: the user's ChatGPT plan, through Codex CLI (`codex login`, `codex logout`). The browser opens OpenAI's own
sign-in page; Codex keeps the tokens in <data>/codex/auth.json, as it does for anyone who installs it.

Same public methods as auth.Account, so main.py treats both alike. No request to a model is made here.
"""
import asyncio
import base64
import glob
import json
import os
import re
import subprocess
import threading
import time

from codex_runtime import codex_args, codex_environment, codex_home
from copilot_runtime import NO_WINDOW, friendly

LOGIN_LIMIT = 900
URL = re.compile(r'https://auth\.openai\.com/\S+')
# The model offered first and used when nothing was chosen: the account's light model. In tests on 2026-12-02 it answered the
# course questions as well as the account default (gpt-6.2-sol, what „auto” runs) at about 1/20 of the plan's usage.
ECONOMIC = re.compile(r'luna', re.I)
USAGE_TTL = 60          # seconds a read of the plan's limits is reused
WINDOWS = {300: '5h', 10080: 'saptamana'}


class CodexAccount:
    """login['stare']: nimic | pornire | browser | verificare | gata | eroare (as in auth.Account)."""

    def __init__(self, folder, data_dir, exe, ambient=False, log=lambda *a, **k: None):
        self.log, self.exe, self.ambient = log, exe, ambient
        self.home = codex_home(data_dir, ambient)
        self.env = codex_environment(folder, self.home, ambient)
        self.login = {'stare': 'nimic'}
        self._proc = None
        self._lock = threading.Lock()
        self._usage = (0, None)         # (monotonic time, last read)

    @staticmethod
    def call(coro, timeout=None):
        return asyncio.run(coro if timeout is None else asyncio.wait_for(coro, timeout))

    def _run(self, *command, timeout=60):
        os.makedirs(self.home, exist_ok=True)
        return subprocess.run(codex_args(self.exe, *command), env=self.env, cwd=self.home, stdin=subprocess.DEVNULL,
                              capture_output=True, timeout=timeout, creationflags=NO_WINDOW)

    # ---- status, models --------------------------------------------------------------------------------------
    def _auth(self):
        try:
            with open(os.path.join(self.home, 'auth.json'), encoding='utf-8') as f:
                d = json.load(f)
            return d if isinstance(d, dict) else {}
        except (OSError, ValueError):
            return {}

    def _status(self):
        tokens = self._auth().get('tokens') or {}
        name = 'ChatGPT'
        try:        # the e-mail is only shown; nothing is decided by it
            body = tokens['id_token'].split('.')[1]
            name = json.loads(base64.urlsafe_b64decode(body + '=' * (-len(body) % 4))).get('email') or name
        except (KeyError, IndexError, ValueError, AttributeError):
            pass
        return {'conectat': bool(tokens.get('refresh_token') or tokens.get('access_token')), 'cont': name, 'gazda': 'chatgpt.com'}

    async def status(self):
        return self._status()

    async def models(self):
        """The account's models as Codex lists them. `codex debug models` fetches the list (no question, no tokens) and saves
        it in models_cache.json; if that fails, the list Codex saved last. Empty = only „Implicit” is offered."""
        catalog = None
        try:
            r = await asyncio.to_thread(self._run, 'debug', 'models', timeout=45)
            if r.returncode == 0:
                catalog = json.loads(r.stdout.decode('utf-8', 'replace'))
            else:
                self.log('modele_eroare', furnizor='chatgpt', cod=r.returncode, stderr=r.stderr.decode('utf-8', 'replace')[-500:])
        except (OSError, ValueError, subprocess.TimeoutExpired) as e:
            self.log('modele_eroare', furnizor='chatgpt', eroare=f'{type(e).__name__}: {e}')
        try:
            if not isinstance(catalog, dict):
                with open(os.path.join(self.home, 'models_cache.json'), encoding='utf-8') as f:
                    catalog = json.load(f)
            listed = [{'id': m['slug'], 'nume': m.get('display_name') or m['slug']} for m in catalog.get('models') or []
                      if m.get('visibility') == 'list' and m.get('slug')]
        except (OSError, ValueError, AttributeError, TypeError, KeyError):
            return []
        best = next((m for m in listed if ECONOMIC.search(m['id'])), None)     # the catalog lists the newest first
        if best:
            best['recomandat'] = True
        return listed

    # ---- the plan's usage ------------------------------------------------------------------------------------
    def _read_limits(self):
        """Asks Codex's own app-server (`account/rateLimits/read`): an account request, no question and no tokens."""
        os.makedirs(self.home, exist_ok=True)
        proc = subprocess.Popen(codex_args(self.exe, 'app-server'), env=self.env, cwd=self.home, stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, creationflags=NO_WINDOW)
        timer = threading.Timer(30, proc.kill)
        timer.daemon = True
        timer.start()
        try:
            for msg in ({'id': 1, 'method': 'initialize', 'params': {'clientInfo': {'name': 'asistent', 'version': '1'}}},
                        {'method': 'initialized'},
                        {'id': 2, 'method': 'account/rateLimits/read', 'params': {'excludeResetCreditDetails': True}}):
                proc.stdin.write((json.dumps(msg) + '\n').encode())
            proc.stdin.flush()
            for raw in proc.stdout:
                try:
                    msg = json.loads(raw)
                except ValueError:
                    continue
                if msg.get('id') == 2:
                    if 'error' in msg:
                        raise RuntimeError(str(msg['error'])[:300])
                    return msg.get('result') or {}
            raise RuntimeError('codex app-server ended without an answer')
        finally:
            timer.cancel()
            proc.kill()

    async def usage(self, fresh=False):
        """{plan, blocat, ferestre: [{fel: 5h|saptamana|<n>min, procent, resetare (unix s)}]} as ChatGPT counts Codex use;
        None when it cannot be read. `fresh` after a question; otherwise a read younger than USAGE_TTL is reused."""
        at, last = self._usage
        if last is not None and not fresh and time.monotonic() - at < USAGE_TTL:
            return last
        try:
            r = await asyncio.to_thread(self._read_limits)
            lim = r.get('rateLimits') or {}
            windows = [{'fel': WINDOWS.get(w.get('windowDurationMins'), f"{w.get('windowDurationMins')}min"),
                        'procent': max(0, min(100, round(w.get('usedPercent') or 0))), 'resetare': w.get('resetsAt')}
                       for w in (lim.get('primary'), lim.get('secondary')) if isinstance(w, dict)]
            out = {'plan': lim.get('planType'), 'ferestre': windows,
                   'blocat': r.get('ordinaryUsageAllowed') is False or bool(lim.get('rateLimitReachedType'))}
        except Exception as e:
            self.log('consum_eroare', eroare=f'{type(e).__name__}: {e}')
            out = None
        self._usage = (time.monotonic(), out)
        return out

    # ---- sign-in ---------------------------------------------------------------------------------------------
    async def begin_login(self, host, method, open_url):
        await self.cancel_login()
        self.login = {'stare': 'pornire'}
        threading.Thread(target=self._login, daemon=True).start()

    async def cancel_login(self):
        with self._lock:
            proc, self._proc = self._proc, None
        if proc and proc.poll() is None:
            proc.kill()
        self.login = {'stare': 'nimic'}

    def answer_consent(self, yes):
        pass

    def _login(self):
        """`codex login` opens the browser itself, waits on 127.0.0.1:1455 and saves the account."""
        text = []
        try:
            os.makedirs(self.home, exist_ok=True)
            proc = subprocess.Popen(codex_args(self.exe, 'login'), env=self.env, cwd=self.home, stdin=subprocess.DEVNULL,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, creationflags=NO_WINDOW)
            with self._lock:
                self._proc = proc
            timer = threading.Timer(LOGIN_LIMIT, proc.kill)
            timer.daemon = True
            timer.start()
            started = time.monotonic()
            for raw in proc.stdout:
                line = raw.decode('utf-8', 'replace').strip()
                text.append(line)
                m = URL.search(line)
                if m and self._proc is proc:
                    self.login = {'stare': 'browser', 'url': m[0]}
            code = proc.wait()
            timer.cancel()
            if self._proc is not proc:          # cancelled, or a newer attempt runs
                return
            self._proc = None
            if code == 0 and self._status()['conectat']:
                self.login = {'stare': 'gata'}
                return
            out = ' | '.join(t for t in text if t and not URL.search(t))[-600:]
            raise RuntimeError('login timeout' if time.monotonic() - started > LOGIN_LIMIT - 5 else f'codex login {code}: {out}')
        except Exception as e:
            self.log('conectare_eroare', furnizor='chatgpt', eroare=f'{type(e).__name__}: {e}')
            low = str(e).lower()
            msg = ('Conectarea a durat prea mult. Încercați din nou.' if 'login timeout' in low else
                   'Conectarea a fost refuzată. Încercați din nou.' if 'denied' in low or 'cancel' in low else
                   'O altă conectare la ChatGPT este deja în curs pe acest calculator (portul 1455 este ocupat). Închideți-o și '
                   'încercați din nou.' if 'address' in low and 'use' in low or '1455' in low and 'bind' in low else
                   friendly(e, 'chatgpt'))
            self.login = {'stare': 'eroare', 'mesaj': msg, 'detalii': str(e)[:600]}

    # ---- sign-out --------------------------------------------------------------------------------------------
    async def logout(self):
        await self.cancel_login()
        if self.ambient:            # development: the account belongs to the Codex installed on this computer
            return
        r = await asyncio.to_thread(self._run, 'logout')
        if self._status()['conectat']:
            raise RuntimeError(f'codex logout {r.returncode}: {r.stderr.decode("utf-8", "replace")[-300:]}')

    async def restart(self):
        pass

    async def forget_session(self, sid):
        """Deletes the saved Codex session of a deleted conversation."""
        if re.fullmatch(r'[0-9a-f-]{20,40}', sid or ''):
            for path in glob.glob(os.path.join(self.home, 'sessions', '*', '*', '*', f'rollout-*-{sid}.jsonl')):
                try:
                    os.remove(path)
                except OSError:
                    pass
