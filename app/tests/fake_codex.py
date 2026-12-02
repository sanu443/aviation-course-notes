"""Stands in for codex.exe: same arguments, same JSON lines (recorded from Codex CLI 0.173). The question chooses the behaviour."""
import base64
import json
import os
import sys
import time
import uuid

args = sys.argv[1:]
home = os.environ['CODEX_HOME']
os.makedirs(home, exist_ok=True)
auth = os.path.join(home, 'auth.json')
sys.stdout.reconfigure(encoding='utf-8')


def out(kind, **d):
    print(json.dumps({'type': kind, **d}), flush=True)


def item(kind, what, **d):
    out(kind, item={'id': 'item_1', 'type': what, **d})


if args[0] == 'login':
    print('Starting local login server on http://localhost:1455.\nIf your browser did not open, navigate to this URL to authenticate:\n\n'
          'https://auth.openai.com/oauth/authorize?response_type=code&client_id=app_x&state=SECRETSTATE123456\n', flush=True)
    mode = os.environ.get('FAKE_CODEX_LOGIN', '')
    if mode == 'asteapta':
        time.sleep(60)
    if mode == 'refuz':
        print('Error: login was denied', file=sys.stderr)
        sys.exit(1)
    claims = base64.urlsafe_b64encode(json.dumps({'email': 'pilot@example.com'}).encode()).rstrip(b'=').decode()
    with open(auth, 'w') as f:
        json.dump({'auth_mode': 'chatgpt', 'tokens': {'id_token': f'e30.{claims}.x', 'access_token': 'a', 'refresh_token': 'r'}}, f)
    print('Successfully logged in')
    sys.exit(0)
if args[0] == 'logout':
    if os.path.exists(auth):
        os.remove(auth)
    sys.exit(0)

if args[:2] == ['debug', 'models']:       # the account's catalog; Codex also saves it as models_cache.json
    if os.environ.get('FAKE_CODEX_MODELS') == 'cade':
        print('Error: failed to refresh models', file=sys.stderr)
        sys.exit(1)
    print(json.dumps({'models': [{'slug': 'gpt-x', 'display_name': 'GPT-X', 'visibility': 'list'},
                                 {'slug': 'gpt-x-luna', 'display_name': 'GPT-X-Luna', 'visibility': 'list'},
                                 {'slug': 'intern', 'display_name': 'Intern', 'visibility': 'hide'}]}))
    sys.exit(0)
if args[0] == 'app-server':       # JSON-RPC lines on stdin/stdout; only what the app asks (the plan's limits)
    used = json.loads(os.environ.get('FAKE_CODEX_USAGE') or '[12, 3]')
    for raw in sys.stdin:
        msg = json.loads(raw)
        print(json.dumps({'method': 'remoteControl/status/changed', 'params': {'status': 'disabled'}}), flush=True)
        if msg.get('id') == 1:
            print(json.dumps({'id': 1, 'result': {'userAgent': 'fake', 'codexHome': home}}), flush=True)
        elif msg.get('id') == 2 and used == 'eroare':
            print(json.dumps({'id': 2, 'error': {'code': -32600, 'message': 'not signed in'}}), flush=True)
        elif msg.get('id') == 2:
            win = lambda p, m, r: {'usedPercent': p, 'windowDurationMins': m, 'resetsAt': r}  # noqa: E731
            print(json.dumps({'id': 2, 'result': {
                'ordinaryUsageAllowed': used[0] < 100 and used[1] < 100,
                'rateLimits': {'limitId': 'codex', 'primary': win(used[0], 300, 1796247937), 'secondary': win(used[1], 10080, 1796816564),
                               'planType': 'plus', 'rateLimitReachedType': 'rate_limit_reached' if max(used) >= 100 else None}}}), flush=True)
    sys.exit(0)
assert args[0] == 'exec' and args[-1] == '-', args
resume = args[1] == 'resume'
prompt = sys.stdin.buffer.read().decode('utf-8')
sid = args[-2] if resume else str(uuid.uuid4())
with open(os.path.join(home, 'apeluri.jsonl'), 'a', encoding='utf-8') as f:
    f.write(json.dumps({'args': args, 'prompt': prompt, 'cwd': os.getcwd(), 'path': os.environ['PATH'], 'resume': resume,
                        'env': sorted(k for k in os.environ if k.startswith(('OPENAI', 'CODEX')))}) + '\n')
if resume and sid.startswith('00000000'):
    print(f'Error: thread/resume: thread/resume failed: no rollout found for thread id {sid} (code -32600)', file=sys.stderr)
    sys.exit(1)
out('thread.started', thread_id=sid)
print('not json', flush=True)
out('turn.started')
if 'FARACONT' in prompt:
    for n in (1, 2):
        out('error', message=f'Reconnecting... {n}/5 (unexpected status 401 Unauthorized: Missing bearer or basic authentication in header)')
    out('turn.failed', error={'message': 'unexpected status 401 Unauthorized: Missing bearer or basic authentication in header'})
    sys.exit(0)
if 'LIMITA' in prompt:
    out('turn.failed', error={'message': "You've hit your usage limit. Upgrade to Pro or try again in 3 hours."})
    sys.exit(0)
if 'CADE' in prompt:
    os._exit(3)
cmd = '"C:\\\\Windows\\\\System32\\\\WindowsPowerShell\\\\v1.0\\\\powershell.exe" -NoProfile -Command \'python tools/kb.py ask "ce e QNH" -c met\''
item('item.completed', 'agent_message', text='Caut în cursuri.')
item('item.started', 'command_execution', command=cmd, aggregated_output='', exit_code=None, status='in_progress')
time.sleep(0.2)
if 'BLOCAT' in prompt:
    item('item.completed', 'command_execution', command=cmd, exit_code=1, status='failed',
         aggregated_output='Traceback (most recent call last):\n  File "tools/kb.py"\nFileNotFoundError: kb/CAUTARE.md token=eyJhbGciOiJSUzI1NiJ9.eyJzdWIiOiJ4In0.c2lnbmF0dXJl')
else:
    item('item.completed', 'command_execution', command=cmd, exit_code=0, status='completed', aggregated_output='- QNH … (met/10/02)')
if 'LENT' in prompt:
    time.sleep(30)
item('item.completed', 'agent_message', text=f'**QNH** prin Codex.\n\nAi întrebat: {prompt}\n\n*Sursă: met/10/02*')
out('turn.completed', usage={'input_tokens': 20, 'cached_input_tokens': 0, 'output_tokens': 10})
