"""Lets copilot.exe answer with the user's ChatGPT plan: a local address (127.0.0.1) that Copilot CLI uses as its own model
provider (`copilot help providers-env`) and that forwards to OpenAI's Responses API with the token kept by chatgpt.py.

Only the differences documented for ChatGPT plan usage are adjusted (siwc/token-sharing-open-source/preview-limitations):
unsupported fields are dropped, function tools are grouped in one namespace. Prompt, instructions and answers pass unchanged.
"""
import json
import secrets
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from chatgpt import API, ChatGPTError, api_error

UNSUPPORTED = ('background', 'conversation', 'max_output_tokens', 'max_tool_calls', 'metadata', 'moderation', 'multi_agent', 'prompt',
               'prompt_cache_retention', 'safety_identifier', 'temperature', 'top_logprobs', 'top_p', 'truncation', 'user',
               'previous_response_id')
NAMESPACE = 'copilot'
CALLS = ('function_call', 'custom_tool_call')


def adapt(body):
    """Copilot CLI's request -> what the ChatGPT plan accepts."""
    out = {k: v for k, v in body.items() if k not in UNSUPPORTED}
    out['store'], out['stream'] = False, True
    mine, rest = [], []
    for t in body.get('tools') or []:
        if t.get('type') in ('function', 'custom'):
            mine.append(t)
        elif t.get('type') in ('web_search', 'namespace'):
            rest.append(t)                  # hosted tools other than web search are refused on this route
    if mine:
        rest.insert(0, {'type': 'namespace', 'name': NAMESPACE, 'description': 'Tools of the assistant.', 'tools': mine})
    if 'tools' in body:
        out['tools'] = rest
    choice = body.get('tool_choice')
    if isinstance(choice, dict) and choice.get('type') in ('function', 'custom'):
        out['tool_choice'] = {**choice, 'namespace': NAMESPACE}
    items = body.get('input')
    if isinstance(items, str):
        items = [{'type': 'message', 'role': 'user', 'content': items}]
    fixed = []
    for i in items or []:
        if i.get('type') in CALLS and mine:
            i = {'namespace': NAMESPACE, **i}
        elif i.get('role') == 'system':
            i = {**i, 'role': 'developer'}
        fixed.append(i)
    out['input'] = fixed
    return out


class Relay:
    def __init__(self, account, log=lambda msg: None):
        self.account, self.log = account, log
        self.key = secrets.token_urlsafe(24)        # only the copilot.exe started by this app knows it
        self.error = None                           # last refusal of OpenAI, clearer than the CLI's own text
        self._server = None
        self._lock = threading.Lock()

    def env(self, model):
        """Environment variables for copilot.exe; starts the local address at first use."""
        self.error = None
        with self._lock:
            if self._server is None:
                relay = self

                class H(Handler):
                    owner = relay
                self._server = ThreadingHTTPServer(('127.0.0.1', 0), H)
                self._server.daemon_threads = True
                threading.Thread(target=self._server.serve_forever, daemon=True).start()
        return {'COPILOT_PROVIDER_BASE_URL': f'http://127.0.0.1:{self._server.server_address[1]}/v1', 'COPILOT_PROVIDER_TYPE': 'openai',
                'COPILOT_PROVIDER_WIRE_API': 'responses', 'COPILOT_PROVIDER_BEARER_TOKEN': self.key, 'COPILOT_MODEL': model,
                'NO_PROXY': '127.0.0.1,localhost'}

    def open(self, body):
        """The streaming answer of OpenAI; one fresh token if the saved one was refused."""
        for renew in (False, True):
            req = urllib.request.Request(API + '/responses', body, {
                'Authorization': 'Bearer ' + self.account.token(renew), 'Content-Type': 'application/json', 'Accept': 'text/event-stream'})
            try:
                return urllib.request.urlopen(req, timeout=300)
            except urllib.error.HTTPError as e:
                raw = e.read(20000)
                if e.code != 401 or renew or b'subscription_sharing' in raw:
                    raise api_error(e.code, raw) from None


class Handler(BaseHTTPRequestHandler):
    owner = None

    def log_message(self, *a):
        pass

    def fail(self, status, text, code=''):
        raw = json.dumps({'error': {'message': text, 'type': 'chatgpt', 'code': code}}).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get('Content-Length') or 0))
        if not secrets.compare_digest((self.headers.get('Authorization') or '').encode(), b'Bearer ' + self.owner.key.encode()):
            return self.fail(403, 'forbidden')
        if self.path.split('?')[0] != '/v1/responses':
            return self.fail(404, 'not found')
        try:
            up = self.owner.open(json.dumps(adapt(json.loads(raw)), ensure_ascii=False).encode())
        except ChatGPTError as e:
            self.owner.error = e
            self.owner.log(f'ChatGPT: {e}')
            return self.fail(e.status_code or 502, str(e), e.code)
        except OSError as e:
            self.owner.error = ChatGPTError(f'chatgpt network: {e}')
            self.owner.log(f'ChatGPT: {type(e).__name__}: {e}')
            return self.fail(502, f'chatgpt network: {e}')
        except (ValueError, AttributeError) as e:
            return self.fail(400, f'bad request: {e}')
        with up:
            try:
                self.send_response(up.status)
                self.send_header('Content-Type', up.headers.get('Content-Type') or 'text/event-stream')
                self.end_headers()
                while chunk := up.read1(65536):
                    self.wfile.write(chunk)
                    self.wfile.flush()
            except OSError:
                pass            # the question was stopped, or OpenAI's connection dropped: the CLI sees the end of the stream
