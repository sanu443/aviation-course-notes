"""ChatGPT plan: sign-in, tokens, the relay and the real copilot.exe behind it. OpenAI is scripted; nothing leaves this computer."""
import base64
import hashlib
import json
import os
import random
import sys
import threading
import time
import urllib.request
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import pytest

import chatgpt
import chatgpt_relay
from chatgpt import ChatGPT, ChatGPTError, PLAN
from conftest import REPO, wait_for
from copilot_runtime import friendly
from test_server import api, calls, chat

COPILOT = os.path.expandvars(r'%LOCALAPPDATA%\GitHubCopilotCLI\copilot.exe')
MIME = {'json': 'application/json', 'sse': 'text/event-stream'}


def b64u(b):
    return base64.urlsafe_b64encode(b).rstrip(b'=').decode()


# ---- a small RSA key, only for these tests ----
def prime(bits, rnd=random.Random(7)):
    while True:
        p = rnd.getrandbits(bits) | (1 << (bits - 1)) | (1 << (bits - 2)) | 1
        if p % 65537 != 1 and all(pow(a, p - 1, p) == 1 for a in (2, 3, 5, 7, 11)):
            return p


P, Q = prime(512), prime(512)
N, D = P * Q, pow(65537, -1, (P - 1) * (Q - 1))
KEYS = [{'kid': 'k1', 'kty': 'RSA', 'n': b64u(N.to_bytes(128, 'big')), 'e': 'AQAB'}]


def id_token(**claims):
    c = {'iss': chatgpt.ISSUER, 'aud': 'oaiapp_1', 'sub': 'user-1', 'email': 'pilot@example.com', 'exp': time.time() + 600, **claims}
    signed = b64u(json.dumps({'alg': 'RS256', 'kid': 'k1'}).encode()) + '.' + b64u(json.dumps(c).encode())
    t = bytes.fromhex('3031300d060960864801650304020105000420') + hashlib.sha256(signed.encode()).digest()
    m = b'\0\1' + b'\xff' * (128 - len(t) - 3) + b'\0' + t
    return signed + '.' + b64u(pow(int.from_bytes(m, 'big'), D, N).to_bytes(128, 'big'))


class OpenAI:
    """auth.openai.com and api.openai.com, as documented."""

    def __init__(self):
        self.forms, self.requests, self.nonce = [], [], ''
        self.scope, self.claims = chatgpt.SCOPES, {}
        self.token_error = self.models_401 = self.revoke = None
        self.answer = None          # function(body) -> (status, kind, bytes)
        self.n = 0
        outer = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def send(self, status, data, kind='json'):
                raw = data if isinstance(data, bytes) else json.dumps(data).encode()
                self.send_response(status)
                self.send_header('Content-Type', MIME[kind])
                self.send_header('Content-Length', str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def do_GET(self):
                if self.path == '/jwks':
                    return self.send(200, {'keys': KEYS})
                if outer.models_401 == self.headers['Authorization']:
                    return self.send(401, {'detail': 'expired'})
                self.send(200, {'models': [{'slug': 'gpt-ascuns', 'visibility': 'hide'},
                                           {'slug': 'gpt-a', 'display_name': 'GPT A', 'visibility': 'list'}]})

            def do_POST(self):
                raw = self.rfile.read(int(self.headers['Content-Length']))
                if self.path.endswith('/responses'):
                    body = json.loads(raw)
                    outer.requests.append((self.headers['Authorization'], body))
                    status, kind, data = outer.answer(body)
                    return self.send(status, data, kind)
                form = {k: v[0] for k, v in parse_qs(raw.decode()).items()}
                outer.forms.append((self.path, form))
                if self.path == '/revoke':
                    return self.send(outer.revoke or 200, b'')
                if outer.token_error:
                    return self.send(*outer.token_error)
                outer.n += 1
                out = {'access_token': f'at-{outer.n}', 'refresh_token': f'rt-{outer.n}', 'expires_in': 3600, 'scope': outer.scope}
                if form['grant_type'] == 'authorization_code':
                    out['id_token'] = id_token(nonce=outer.nonce, **outer.claims)
                self.send(200, out)
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), H)
        self.server.daemon_threads = True
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.url = f'http://127.0.0.1:{self.server.server_address[1]}'


@pytest.fixture
def openai(monkeypatch):
    o = OpenAI()
    for name, path in (('TOKEN', '/token'), ('REVOKE', '/revoke'), ('JWKS', '/jwks')):
        monkeypatch.setattr(chatgpt, name, o.url + path)
    monkeypatch.setattr(chatgpt, 'API', o.url + '/v1')
    monkeypatch.setattr(chatgpt_relay, 'API', o.url + '/v1')
    yield o
    o.server.shutdown()


@pytest.fixture
def account(tmp_path):
    return ChatGPT(str(tmp_path))


def browser(openai, seen=None, **answer):
    """What the user's browser does: OpenAI sends it back to the loopback address."""
    def open_url(url):
        q = {k: v[0] for k, v in parse_qs(urlparse(url).query).items()}
        openai.nonce = q['nonce']
        if seen is not None:
            seen.append((url, q))
        back = {'code': 'c1', 'state': q['state'], 'client_id': 'oaiapp_1', **answer}
        link = q['redirect_uri'] + '?' + '&'.join(f'{k}={v}' for k, v in back.items() if v is not None)
        threading.Thread(target=lambda: urllib.request.urlopen(link).read(), daemon=True).start()
    return open_url


def sign_in(a, open_url):
    a.call(a.begin_login('', '', open_url))
    assert wait_for(lambda: a.login['stare'] in ('gata', 'eroare'), 15), a.login
    return a.login


# ---- sign-in ----
def test_sign_in(openai, account, tmp_path):
    seen = []
    assert sign_in(account, browser(openai, seen))['stare'] == 'gata'
    url, q = seen[0]
    assert url.startswith('https://auth.openai.com/api/accounts/authorize?')
    assert q['client_id'] == 'dynamic_agent_client' and q['agent_name_hint'] == chatgpt.APP_NAME
    assert q['redirect_uri'].startswith('http://127.0.0.1:') and q['redirect_uri'].endswith('/auth/callback')
    assert q['scope'].split() == ['openid', 'profile', 'email', 'offline_access', 'resource.invoke', PLAN]
    assert q['resource'] == chatgpt.API
    assert q['ext_agent_host_id'].startswith('urn:uuid:') and q['code_challenge_method'] == 'S256'
    _, form = openai.forms[0]
    assert form['grant_type'] == 'authorization_code' and form['client_id'] == 'oaiapp_1' and form['redirect_uri'] == q['redirect_uri']
    assert b64u(hashlib.sha256(form['code_verifier'].encode()).digest()) == q['code_challenge']
    assert account.call(account.status()) == {'conectat': True, 'cont': 'pilot@example.com', 'gazda': 'chatgpt.com'}
    again = ChatGPT(str(tmp_path))          # after a restart
    assert again.connected() and again.host_id() == q['ext_agent_host_id']
    with open(account.file, 'rb') as f:
        raw = f.read()
    assert b'rt-1' not in raw and b'pilot' not in raw       # encrypted


def test_refused_and_declined_plan(openai, account):
    assert 'refuzată' in sign_in(account, browser(openai, error='access_denied', code=None))['mesaj'] and not account.connected()
    openai.scope = 'openid profile email offline_access'
    assert 'planului' in sign_in(account, browser(openai))['mesaj'] and not account.connected()
    seen = []
    openai.scope = chatgpt.SCOPES
    assert sign_in(account, browser(openai, seen, client_id=None))['stare'] == 'gata'      # the registration is reused, consent asked again
    assert seen[0][1]['client_id'] == 'oaiapp_1' and seen[0][1]['prompt'] == 'consent' and 'agent_name_hint' not in seen[0][1]


@pytest.mark.parametrize('claims', [{'aud': 'altul'}, {'iss': 'https://evil.example'}, {'exp': 1}, {'sub': ''}])
def test_bad_id_token(openai, account, claims):
    openai.claims = claims
    assert sign_in(account, browser(openai))['stare'] == 'eroare' and not account.connected()


def test_forged_signature_and_nonce():
    t = id_token(nonce='n')
    assert chatgpt.check_id_token(t, 'oaiapp_1', 'n', KEYS)['sub'] == 'user-1'
    head, body, sig = t.split('.')
    forged = '.'.join([head, b64u(chatgpt.b64(body).replace(b'user-1', b'user-2')), sig])
    none = '.'.join([b64u(b'{"alg":"none","kid":"k1"}'), body, ''])
    for bad, nonce in ((forged, 'n'), (none, 'n'), (t, 'alt'), ('x', 'n'), ('a.b.c', 'n')):
        with pytest.raises(ChatGPTError):
            chatgpt.check_id_token(bad, 'oaiapp_1', nonce, KEYS)


def test_wrong_state_is_ignored_and_cancel(openai, account):
    opened = []
    account.call(account.begin_login('', '', opened.append))
    assert wait_for(lambda: opened)
    q = {k: v[0] for k, v in parse_qs(urlparse(opened[0]).query).items()}
    for path in ('/auth/callback?code=x&state=gresit', '/alta?state=' + q['state']):
        with pytest.raises(urllib.error.HTTPError):
            urllib.request.urlopen(q['redirect_uri'].removesuffix('/auth/callback') + path)
    assert account.login['stare'] == 'browser'
    account.call(account.cancel_login())
    assert account.login['stare'] == 'nimic' and not openai.forms
    time.sleep(0.5)
    with pytest.raises(OSError):        # the address is closed
        urllib.request.urlopen(q['redirect_uri'], timeout=2)


# ---- tokens ----
def test_refresh_rotates_and_expires(openai, account):
    sign_in(account, browser(openai))
    assert account.token() == 'at-1' and len(openai.forms) == 1
    account.record['expira'] = time.time() + 30
    assert account.token() == 'at-2' and account.record['refresh_token'] == 'rt-2'
    form = openai.forms[-1][1]
    assert form['grant_type'] == 'refresh_token' and form['refresh_token'] == 'rt-1' and 'scope' not in form
    openai.token_error = (503, {'detail': 'later'})
    with pytest.raises(ChatGPTError):
        account.token(renew=True)
    assert account.connected()              # a temporary failure keeps the account
    openai.token_error = (400, {'error': 'invalid_grant'})
    with pytest.raises(ChatGPTError):
        account.token(renew=True)
    assert not account.connected() and account.record['client_id'] == 'oaiapp_1'


def test_models(openai, account):
    sign_in(account, browser(openai))
    openai.models_401 = 'Bearer at-1'
    assert account.call(account.models()) == [{'id': 'gpt-a', 'nume': 'GPT A'}]


@pytest.mark.parametrize('revoke', [200, 400])
def test_sign_out(openai, account, tmp_path, revoke):
    sign_in(account, browser(openai))
    openai.revoke = revoke
    account.call(account.logout())
    path, form = openai.forms[-1]
    assert path == '/revoke' and form == {'token': 'rt-1', 'token_type_hint': 'refresh_token', 'client_id': 'oaiapp_1'}
    assert not account.connected() and ChatGPT(str(tmp_path)).record == {}


# ---- the relay ----
def test_adapt_changes_only_what_the_plan_refuses():
    tools = [{'type': 'function', 'name': 'powershell'}, {'type': 'custom', 'name': 'apply_patch'}, {'type': 'file_search'},
             {'type': 'web_search'}]
    body = {'model': 'm', 'instructions': 'I', 'reasoning': {'effort': 'medium'}, 'tools': tools, 'max_output_tokens': 5, 'temperature': 1,
            'store': True, 'input': [{'type': 'message', 'role': 'system', 'content': 's'}, {'type': 'message', 'role': 'user', 'content': 'q'},
                                     {'type': 'function_call', 'name': 'powershell', 'call_id': '1', 'arguments': '{}'},
                                     {'type': 'function_call_output', 'call_id': '1', 'output': 'o'}]}
    out = chatgpt_relay.adapt(body)
    assert out == {'model': 'm', 'instructions': 'I', 'reasoning': {'effort': 'medium'}, 'store': False, 'stream': True,
                   'tools': [{'type': 'namespace', 'name': 'copilot', 'description': 'Tools of the assistant.', 'tools': tools[:2]}, tools[3]],
                   'input': [{'type': 'message', 'role': 'developer', 'content': 's'}, body['input'][1],
                             {**body['input'][2], 'namespace': 'copilot'}, body['input'][3]]}


def events(*items):
    r = {'id': 'resp_1', 'object': 'response', 'created_at': 1, 'model': 'gpt-a', 'status': 'in_progress', 'output': []}
    ev = [{'type': 'response.created', 'response': r}]
    for i, item in enumerate(items):
        ev += [{'type': 'response.output_item.added', 'output_index': i, 'item': item}]
        if item['type'] == 'message':
            text = item['content'][0]['text']
            ev += [{'type': 'response.output_text.delta', 'item_id': item['id'], 'output_index': i, 'content_index': 0, 'delta': text}]
        ev += [{'type': 'response.output_item.done', 'output_index': i, 'item': item}]
    usage = {'input_tokens': 1, 'output_tokens': 1, 'total_tokens': 2, 'input_tokens_details': {'cached_tokens': 0},
             'output_tokens_details': {'reasoning_tokens': 0}}
    ev += [{'type': 'response.completed', 'response': {**r, 'status': 'completed', 'output': list(items), 'usage': usage}}]
    return 200, 'sse', ''.join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in ev).encode()


def post(env, path='/responses', key=None, body=None):
    req = urllib.request.Request(env['COPILOT_PROVIDER_BASE_URL'] + path, json.dumps(body or {'model': 'm', 'input': 'x'}).encode(),
                                 {'Authorization': 'Bearer ' + (key or env['COPILOT_PROVIDER_BEARER_TOKEN'])})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def test_relay(openai, account):
    sign_in(account, browser(openai))
    relay = chatgpt_relay.Relay(account)
    env = relay.env('gpt-a')
    assert env['COPILOT_PROVIDER_BASE_URL'].startswith('http://127.0.0.1:') and 'at-1' not in json.dumps(env)
    assert post(env, key='gresit')[0] == 403 and post(env, '/models')[0] == 404 and not openai.requests
    openai.answer = lambda body: (200, 'sse', b'data: ok\n\n')
    assert post(env) == (200, b'data: ok\n\n')
    assert openai.requests[-1][0] == 'Bearer at-1'
    openai.answer = lambda body: (401, 'json', b'{"detail":"x"}') if openai.requests[-1][0] == 'Bearer at-1' else (200, 'sse', b'nou')
    assert post(env) == (200, b'nou') and account.record['access_token'] == 'at-2'       # refused token: one refresh
    openai.answer = lambda body: (429, 'json', b'{"error":{"code":"subscription_sharing_usage_limit_exceeded","message":"limit"}}')
    assert post(env)[0] == 429 and 'limita de consum' in friendly(relay.error, 'chatgpt')
    relay.env('gpt-a')
    assert relay.error is None


@pytest.mark.parametrize('err,part', [
    ('chatgpt 403 subscription_sharing_user_not_eligible', 'nu permite'), ('chatgpt plan scope missing', 'nu permite'),
    ('chatgpt 400 subscription_sharing_unsupported_capability tool', 'nu acceptă'), ('chatgpt not authenticated', 'expirat'),
    ('chatgpt 429 rate_limit_exceeded', 'Prea multe'), ('<urlopen error [Errno 11001] getaddrinfo failed>', 'Nu mă pot conecta la ChatGPT'),
    ('model not available', 'Modelul ales'), ('chatgpt 503 subscription_sharing_usage_unavailable', 'eroare la ChatGPT')])
def test_messages(err, part):
    assert part in friendly(Exception(err), 'chatgpt')


# ---- the real Copilot CLI, answering through the relay ----
@pytest.mark.skipif(not os.path.exists(COPILOT), reason='Copilot CLI is not installed')
def test_real_cli_searches_the_courses(openai, account, tmp_path):
    from agent import Agent
    sign_in(account, browser(openai))

    def answer(body):
        if any(i.get('type') == 'function_call_output' for i in body['input']):
            return events({'type': 'message', 'id': 'm1', 'role': 'assistant', 'status': 'completed',
                           'content': [{'type': 'output_text', 'text': 'Gata. Sursă: met/10/02', 'annotations': []}]})
        args = json.dumps({'command': 'python tools/kb.py facts met/10/02', 'description': 'x'})
        return events({'type': 'function_call', 'id': 'f1', 'call_id': 'c1', 'name': 'powershell', 'namespace': 'copilot',
                       'arguments': args, 'status': 'completed'})
    openai.answer = answer
    g = Agent(REPO, str(tmp_path), COPILOT)
    seen = []
    import agent as agent_module
    real = agent_module.environment
    agent_module.environment = lambda *a: {**real(*a), 'PATH': os.path.dirname(sys.executable) + os.pathsep + real(*a)['PATH']}
    try:
        env = chatgpt_relay.Relay(account).env('gpt-5.4')
        conv = {'sesiune': str(uuid.uuid4()), 'mesaje': [{'rol': 'user', 'text': 'x'}]}
        assert g.chat(conv, 'Ce e QNH?', 'gpt-5.4', seen.append, threading.Event(), env) == 'Gata. Sursă: met/10/02'
    finally:
        agent_module.environment = real
    assert {'t': 'pas', 'v': 'Citesc ideile principale din met/10/02'} in seen
    first, second = openai.requests[0][1], openai.requests[1][1]
    assert 'Bază de cunoștințe aviație' in json.dumps(first, ensure_ascii=False)        # AGENTS.md reaches the model
    assert not set(first) & set(chatgpt_relay.UNSUPPORTED) and first['store'] is False and first['stream'] is True
    assert first['tools'][0]['type'] == 'namespace' and all(t['type'] in ('namespace', 'web_search') for t in first['tools'])
    call = next(i for i in second['input'] if i.get('type') == 'function_call')
    result = next(i for i in second['input'] if i.get('type') == 'function_call_output')
    assert call['namespace'] == 'copilot' and 'QNH' in json.dumps(result, ensure_ascii=False)


# ---- choosing a subscription in the application ----
@pytest.fixture
def chosen(server, monkeypatch):
    monkeypatch.setattr(server.chatgpt, 'record', {'refresh_token': 'r', 'access_token': 'a', 'scopes': [PLAN], 'email': 'x@example.com',
                                                   'expira': time.time() + 999})

    async def models():
        return [{'id': 'gpt-a', 'nume': 'GPT A'}]
    monkeypatch.setattr(server.chatgpt, 'models', models)
    api(server, 'setari', furnizor='chatgpt')
    yield server
    api(server, 'setari', furnizor='github', model_chatgpt='auto')


def test_choice_of_subscription(chosen):
    s = api(chosen, 'stare')
    assert s['conectat'] and s['cont'] == 'x@example.com' and s['setari']['furnizor'] == 'chatgpt'
    assert api(chosen, 'modele') == [{'id': 'gpt-a', 'nume': 'GPT A'}]
    assert api(chosen, 'setari', furnizor='altul')['furnizor'] == 'chatgpt'
    ev = chat(chosen, 'cu plan')
    assert ev[-1]['t'] == 'gata'
    args = calls(chosen)[-1]['args']
    assert args[-2:] == ['--model', 'gpt-a']
    api(chosen, 'setari', furnizor='github')
    assert api(chosen, 'stare')['cont'] == 'pilot-test'
    chat(chosen, 'acum cu Copilot', id=ev[0]['id'])         # another provider: new CLI session, with the conversation so far
    last = calls(chosen)[-1]['args']
    assert '--model' not in last and 'conversatia_anterioara' in last[0] and 'cu plan' in last[0]
    assert last[last.index('--session-id') + 1] != args[args.index('--session-id') + 1]
