"""Authentication: the user's ChatGPT plan, through OpenAI's documented "Sign in with ChatGPT" for local apps
(developers.openai.com/siwc/token-sharing-open-source). Plain HTTPS and the user's browser: no Codex, no API key, no secret.

Same public methods as auth.Account, so main.py treats both alike. The tokens stay in this process and in <data>/chatgpt/cont.bin
(encrypted by Windows for the current user); copilot.exe only ever sees the local relay (chatgpt_relay.py).
"""
import asyncio
import base64
import ctypes
import hashlib
import json
import os
import secrets
import threading
import time
import urllib.error
import urllib.request
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlencode, urlparse

from copilot_runtime import friendly

ISSUER = 'https://auth.openai.com'
AUTHORIZE, TOKEN = ISSUER + '/api/accounts/authorize', ISSUER + '/api/accounts/oauth/token'
REVOKE, JWKS = ISSUER + '/api/accounts/oauth/revoke', ISSUER + '/.well-known/jwks.json'
API = 'https://api.openai.com/v1'
NEW_CLIENT, APP_NAME = 'dynamic_agent_client', 'Asistent Aeroclubul României'
PLAN = 'chatgpt.tokens.use.direct'
SCOPES = f'openid profile email offline_access resource.invoke {PLAN}'
CALLBACK = '/auth/callback'
LOGIN_LIMIT = 900
TOKEN_FIELDS = ('access_token', 'refresh_token', 'id_token', 'expira', 'scopes')
DEAD = ('invalid_grant', 'invalid_refresh_token', 'token_expired', 'refresh_token_expired', 'refresh_token_invalidated',
        'refresh_token_reused')


class ChatGPTError(Exception):
    """str() carries OpenAI's machine code; copilot_runtime.kind() turns it into Romanian."""

    def __init__(self, text, status_code=None, code=''):
        super().__init__(text)
        self.status_code, self.code = status_code, code


# ---- HTTPS ---------------------------------------------------------------------------------------------------
def http(url, form=None, bearer=None, timeout=60):
    """JSON request; raises ChatGPTError for an error answer, OSError for a network failure."""
    req = urllib.request.Request(url, urlencode(form).encode() if form is not None else None, {'Accept': 'application/json'})
    if bearer:
        req.add_header('Authorization', 'Bearer ' + bearer)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
    except urllib.error.HTTPError as e:
        raise api_error(e.code, e.read(20000)) from None
    return json.loads(raw) if raw.strip() else {}


def api_error(status, raw):
    """OpenAI answers {"error": {"code"}}, {"error": "code"} or {"detail": "text"}."""
    try:
        d = json.loads(raw)
    except ValueError:
        d = {}
    d = d if isinstance(d, dict) else {}
    e = d.get('error')
    if isinstance(e, dict):
        code, text = e.get('code') or e.get('type') or '', e.get('message') or ''
    else:
        code, text = e if isinstance(e, str) else '', d.get('error_description') or d.get('detail') or ''
    return ChatGPTError(f'chatgpt {status} {code} {text}'.strip()[:500], status, code)


# ---- the ID token (RS256), checked with the standard library -------------------------------------------------
def b64(s):
    return base64.urlsafe_b64decode(s + '=' * (-len(s) % 4))


def rs256_valid(n, e, signed, sig):
    size = (n.bit_length() + 7) // 8
    if len(sig) != size:
        return False
    digest = bytes.fromhex('3031300d060960864801650304020105000420') + hashlib.sha256(signed).digest()
    want = b'\0\1' + b'\xff' * (size - len(digest) - 3) + b'\0' + digest
    return secrets.compare_digest(pow(int.from_bytes(sig, 'big'), e, n).to_bytes(size, 'big'), want)


def check_id_token(token, client_id, nonce, keys):
    try:
        head, body, sig = token.split('.')
        h, c = json.loads(b64(head)), json.loads(b64(body))
        key = next(k for k in keys if k.get('kid') == h['kid'] and k.get('kty') == 'RSA')
        n, e = (int.from_bytes(b64(key[x]), 'big') for x in 'ne')
        aud = c['aud'] if isinstance(c['aud'], list) else [c['aud']]
        ok = (h['alg'] == 'RS256' and rs256_valid(n, e, f'{head}.{body}'.encode(), b64(sig)) and c['iss'].rstrip('/') == ISSUER
              and client_id in aud and c['exp'] > time.time() - 60 and c['sub']
              and secrets.compare_digest(str(c['nonce']).encode(), nonce.encode()))
    except (ValueError, KeyError, TypeError, AttributeError, StopIteration):
        ok = False
    if not ok:
        raise ChatGPTError('chatgpt id token invalid')
    return c


# ---- encrypted file ------------------------------------------------------------------------------------------
def dpapi(data, protect):
    """Windows Data Protection: only the same Windows user can read it back."""
    class Blob(ctypes.Structure):
        _fields_ = [('n', ctypes.c_uint32), ('p', ctypes.c_void_p)]
    buffer = ctypes.create_string_buffer(data, len(data))
    src, dst = Blob(len(data), ctypes.cast(buffer, ctypes.c_void_p)), Blob()
    crypt = ctypes.WinDLL('crypt32', use_last_error=True)
    fn = crypt.CryptProtectData if protect else crypt.CryptUnprotectData
    if not fn(ctypes.byref(src), None, None, None, None, 1, ctypes.byref(dst)):       # 1 = never show a window
        raise OSError(f'DPAPI {ctypes.get_last_error()}')
    try:
        return ctypes.string_at(dst.p, dst.n)
    finally:
        free = ctypes.WinDLL('kernel32').LocalFree
        free.argtypes = [ctypes.c_void_p]
        free(dst.p)


def write(path, raw):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + '.tmp', 'wb') as f:
        f.write(raw)
    os.replace(path + '.tmp', path)


# ---- the account ---------------------------------------------------------------------------------------------
class ChatGPT:
    """login['stare']: nimic | pornire | browser | verificare | gata | eroare (as in auth.Account)."""

    def __init__(self, data_dir, log=lambda msg: None):
        self.log = log
        self.file = os.path.join(data_dir, 'chatgpt', 'cont.bin')
        self.host_file = os.path.join(data_dir, 'chatgpt', 'instalare.txt')
        self.login = {'stare': 'nimic'}
        self._lock = threading.RLock()          # the refresh token rotates: one refresh at a time
        self._attempt = None                    # threading.Event that cancels the running sign-in
        self.record = self._load()

    @staticmethod
    def call(coro, timeout=None):
        return asyncio.run(coro if timeout is None else asyncio.wait_for(coro, timeout))

    # ---- storage ---------------------------------------------------------------------------------------------
    def _load(self):
        try:
            with open(self.file, 'rb') as f:
                return json.loads(dpapi(f.read(), False))
        except FileNotFoundError:
            return {}
        except (OSError, ValueError) as e:
            self.log(f'ChatGPT: contul salvat nu poate fi citit: {e}')
            return {}

    def _save(self, record):
        write(self.file, dpapi(json.dumps(record).encode(), True))
        self.record = record

    def _forget_tokens(self):
        """The client registration stays, so that the same account signs in again without a new one."""
        self._save({k: v for k, v in self.record.items() if k not in TOKEN_FIELDS})

    def host_id(self):
        try:
            with open(self.host_file, encoding='ascii') as f:
                v = f.read().strip()
            if v.startswith('urn:uuid:'):
                return v
        except (OSError, ValueError):
            pass
        v = f'urn:uuid:{uuid.uuid4()}'
        write(self.host_file, v.encode())
        return v

    # ---- status, models --------------------------------------------------------------------------------------
    def connected(self):
        r = self.record
        return bool(r.get('refresh_token') and PLAN in r.get('scopes', ()))

    async def status(self):
        return {'conectat': self.connected(), 'cont': self.record.get('email') or 'ChatGPT', 'gazda': 'chatgpt.com'}

    def token(self, renew=False):
        """A valid access token (one hour), refreshed when needed. renew = the server has just refused the saved one."""
        with self._lock:
            r = self.record
            if not self.connected():
                raise ChatGPTError('chatgpt not authenticated', 401)
            if not renew and r.get('expira', 0) > time.time() + 120:
                return r['access_token']
            try:
                t = http(TOKEN, {'grant_type': 'refresh_token', 'client_id': r['client_id'], 'refresh_token': r['refresh_token'],
                                 'resource': API})
            except ChatGPTError as e:
                if e.code in DEAD:
                    self.log(f'ChatGPT: conectarea a expirat ({e.code})')
                    self._forget_tokens()
                    raise ChatGPTError('chatgpt not authenticated', 401) from None
                raise
            self._save({**r, **self._tokens(t, r)})
            if not self.connected():
                raise ChatGPTError('chatgpt plan scope missing', 403, 'plan')
            return self.record['access_token']

    @staticmethod
    def _tokens(t, old):
        return {'access_token': t['access_token'], 'refresh_token': t.get('refresh_token') or old.get('refresh_token'),
                'id_token': t.get('id_token') or old.get('id_token'), 'expira': time.time() + int(t.get('expires_in') or 3600),
                'scopes': t['scope'].split() if t.get('scope') else old.get('scopes', [])}

    def _models(self):
        try:
            d = http(API + '/models', bearer=self.token())
        except ChatGPTError as e:
            if e.status_code != 401:
                raise
            d = http(API + '/models', bearer=self.token(renew=True))
        return [{'id': m['slug'], 'nume': m.get('display_name') or m['slug']} for m in d.get('models') or []
                if m.get('visibility') == 'list' and m.get('slug')]

    async def models(self):
        return await asyncio.to_thread(self._models)

    # ---- sign-in ---------------------------------------------------------------------------------------------
    async def begin_login(self, host, method, open_url):
        await self.cancel_login()
        self.login = {'stare': 'pornire'}
        self._attempt = stop = threading.Event()
        threading.Thread(target=self._login, args=(open_url, stop), daemon=True).start()

    async def cancel_login(self):
        if self._attempt:
            self._attempt.set()
        self.login = {'stare': 'nimic'}

    def answer_consent(self, yes):
        pass

    def _state(self, stop, **kw):
        if not stop.is_set():
            self.login = kw

    def _login(self, open_url, stop):
        try:
            back = self._authorize(open_url, stop)
            if back is None:
                return
            self._state(stop, stare='verificare')
            self._exchange(back, stop)
            self._state(stop, stare='gata')
        except Exception as e:
            self.log(f'Conectare ChatGPT eșuată: {type(e).__name__}: {e}')
            low = str(e).lower()
            msg = ('Conectarea a fost refuzată. Încercați din nou.' if 'access_denied' in low else
                   'Conectarea a durat prea mult. Încercați din nou.' if 'login timeout' in low else friendly(e, 'chatgpt'))
            self._state(stop, stare='eroare', mesaj=msg, detalii=str(e)[:600])

    def _authorize(self, open_url, stop):
        """Open OpenAI's page in the browser and wait for its answer on a loopback address; None = cancelled."""
        state, nonce, verifier = (secrets.token_urlsafe(48) for _ in range(3))
        answer, done = {}, threading.Event()

        class Callback(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                u = urlparse(self.path)
                q = {k: v[0] for k, v in parse_qs(u.query).items()}
                ok = u.path == CALLBACK and secrets.compare_digest(q.get('state', '').encode(), state.encode())
                page = ('Puteți închide această pagină și reveni în aplicație.' if ok else 'Cerere necunoscută.').encode()
                self.send_response(200 if ok else 404)
                self.send_header('Content-Type', 'text/plain; charset=utf-8')
                self.send_header('Content-Length', str(len(page)))
                self.end_headers()
                self.wfile.write(page)
                if ok and not done.is_set():
                    answer.update(q)
                    done.set()
        server = ThreadingHTTPServer(('127.0.0.1', 0), Callback)
        server.daemon_threads = True
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            redirect = f'http://127.0.0.1:{server.server_address[1]}{CALLBACK}'
            known = self.record.get('client_id')
            p = {'client_id': known or NEW_CLIENT, 'ext_agent_host_id': self.host_id(), 'response_type': 'code',
                 'redirect_uri': redirect, 'scope': SCOPES, 'resource': API, 'state': state, 'nonce': nonce,
                 'code_challenge_method': 'S256',
                 'code_challenge': base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b'=').decode()}
            if not known:
                p['agent_name_hint'] = APP_NAME
            if self.record.get('fara_plan'):        # signed in before without allowing plan usage: ask again
                p['prompt'] = 'consent'
            url = f'{AUTHORIZE}?{urlencode(p)}'
            self._state(stop, stare='browser', url=url)
            if not stop.is_set():
                open_url(url)
            end = time.monotonic() + LOGIN_LIMIT
            while not done.wait(0.2):
                if stop.is_set():
                    return None
                if time.monotonic() > end:
                    raise ChatGPTError('login timeout')
        finally:
            server.shutdown()
            server.server_close()
        if answer.get('error'):
            raise ChatGPTError(f"{answer['error']} {answer.get('error_description', '')}".strip())
        issued = answer.get('client_id')
        if known and issued and issued != known:
            raise ChatGPTError('chatgpt client id mismatch')
        client = known or issued
        if not client or client == NEW_CLIENT or not answer.get('code'):
            raise ChatGPTError('chatgpt registration incomplete')
        return {'client_id': client, 'code': answer['code'], 'code_verifier': verifier, 'redirect_uri': redirect, 'nonce': nonce}

    def _exchange(self, back, stop):
        t = http(TOKEN, {'grant_type': 'authorization_code', 'resource': API,
                         **{k: back[k] for k in ('client_id', 'code', 'code_verifier', 'redirect_uri')}})
        who = check_id_token(t['id_token'], back['client_id'], back['nonce'], http(JWKS)['keys'])
        with self._lock:
            if stop.is_set():
                return
            old = self.record
            if old.get('client_id') == back['client_id'] and old.get('subject') not in (None, who['sub']):
                raise ChatGPTError('chatgpt account mismatch')
            new = {'client_id': back['client_id'], 'subject': who['sub'], 'email': who.get('email') or who.get('name') or 'ChatGPT',
                   **self._tokens(t, {})}
            new['fara_plan'] = PLAN not in new['scopes']
            self._save(new)
        if new['fara_plan']:
            raise ChatGPTError('chatgpt plan scope missing', 403, 'plan')

    # ---- sign-out --------------------------------------------------------------------------------------------
    def _logout(self):
        with self._lock:
            r = self.record
            if r.get('refresh_token'):
                for pause in (0, 1, 3):
                    time.sleep(pause)
                    try:
                        http(REVOKE, {'token': r['refresh_token'], 'token_type_hint': 'refresh_token', 'client_id': r['client_id']},
                             timeout=15)
                        break
                    except (ChatGPTError, OSError) as e:
                        self.log(f'ChatGPT: revocare: {e}')
                        if getattr(e, 'status_code', 500) < 500:
                            break
            # The registration belongs to one ChatGPT account; without it the next sign-in may be a different account.
            self._save({})
        self.login = {'stare': 'nimic'}

    async def logout(self):
        await self.cancel_login()
        await asyncio.to_thread(self._logout)

    # ---- nothing to do here (auth.Account needs them) ----------------------------------------------------------
    async def restart(self):
        pass

    async def forget_session(self, sid):
        pass
