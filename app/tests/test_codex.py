"""ChatGPT plan through Codex CLI: command line, events, sign-in, choice of subscription, the journal; and the real codex.exe
behind a scripted OpenAI (nothing leaves this computer, no account is used)."""
import json
import os
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from codex_account import CodexAccount
from codex_agent import CodexAgent, CodexTurn, codex_command
from codex_runtime import LEAN, SETTINGS, codex_environment
from conftest import APP, HERE, REPO, wait_for
from copilot_runtime import CHATGPT_MESSAGES, CopilotError, friendly
from journal import Journal, clean
from test_server import api, chat

FAKE = [sys.executable, os.path.join(HERE, 'fake_codex.py')]
CODEX = os.environ.get('ASISTENT_CODEX') or os.path.join(APP, '.runtime', 'codex', 'codex-x86_64-pc-windows-msvc.exe')


# ---- the wrapper adds nothing ----
def test_command_line():
    cmd = codex_command('codex.exe')
    assert cmd[:4] == ['codex.exe', 'exec', '--json', '--skip-git-repo-check'] and cmd[-1] == '-'       # the question: stdin
    assert [cmd[i + 1] for i, a in enumerate(cmd) if a == '-c'] == list(SETTINGS) + list(LEAN)
    assert 'sandbox_mode="read-only"' in SETTINGS and 'windows.sandbox="unelevated"' in SETTINGS
    assert '-m' not in cmd
    again = codex_command('codex.exe', 'abc-1', 'gpt-x')
    assert again[1:3] == ['exec', 'resume'] and again[-4:] == ['-m', 'gpt-x', 'abc-1', '-']


def test_no_extra_prompt_or_tools_in_source():
    for name in ('codex_agent.py', 'codex_runtime.py'):
        with open(os.path.join(APP, name), encoding='utf-8') as f:
            src = f.read()
        for word in ('developer_instructions', 'base_instructions', 'model_instructions', 'dangerously', 'danger-full-access',
                     'workspace-write', 'mcp_servers'):
            assert word not in src, word


def test_environment(tmp_path, monkeypatch):
    monkeypatch.setenv('OPENAI_API_KEY', 'x')
    monkeypatch.setenv('CODEX_HOME', 'altundeva')
    folder = str(tmp_path / 'cunostinte')
    account, agent = CodexAccount(folder, str(tmp_path), 'c.exe'), CodexAgent(folder, str(tmp_path), 'c.exe')
    env = codex_environment(folder, agent.home)
    assert account.home == agent.home == str(tmp_path / 'codex') and account.env == env
    assert env['CODEX_HOME'] == agent.home and 'OPENAI_API_KEY' not in env
    assert env['PATH'].split(os.pathsep)[0] == str(tmp_path / 'python')


# ---- reading Codex's output ----
def turn(*events):
    seen, logged = [], []
    t = CodexTurn(seen.append, lambda ev, **kw: logged.append((ev, kw)))
    for e in events:
        t.feed(e if isinstance(e, str) else json.dumps(e))
    return t, seen, logged


def item(kind, what, **d):
    return {'type': 'item.' + kind, 'item': {'id': 'i', 'type': what, **d}}


CMD = '"C:\\\\Windows\\\\powershell.exe" -NoProfile -Command \'python tools/kb.py ask "ce e QNH" -c met\''


def test_answer_after_a_search():
    t, seen, logged = turn({'type': 'thread.started', 'thread_id': 'T1'}, 'nu e json', {'type': 'turn.started'},
                           item('completed', 'agent_message', text='Caut.'),
                           item('started', 'command_execution', command=CMD), item('completed', 'command_execution', command=CMD, exit_code=0, aggregated_output='x' * 50),
                           item('completed', 'agent_message', text='Răspuns'), {'type': 'turn.completed', 'usage': {'input_tokens': 1}})
    assert (t.answer, t.session, t.ended, t.failed, t.tools) == ('Răspuns', 'T1', True, False, 1)
    assert {'t': 'pas', 'v': 'Caut în cursuri: „ce e QNH”'} in seen and seen[-2:] == [{'t': 'sterge'}, {'t': 'delta', 'v': 'Răspuns'}]
    assert logged == [('comanda', {'cli': 'codex', 'comanda': CMD, 'cod': 0, 'caractere': 50})]       # no output kept when it worked


def test_failed_command_output_is_journaled():
    _, _, logged = turn(item('completed', 'command_execution', command=CMD, exit_code=1, aggregated_output='Traceback (most recent call last):\nFileNotFoundError'))
    assert logged[0][1]['iesire'].endswith('FileNotFoundError') and logged[0][1]['cod'] == 1


def test_retries_are_not_errors_but_a_failed_turn_is():
    t, _, _ = turn({'type': 'error', 'message': 'Reconnecting... 1/5 (x)'}, item('completed', 'error', message='Model metadata for `m` not found.'),
                   item('completed', 'agent_message', text='ok'), {'type': 'turn.completed'})
    assert t.error is None and not t.failed and t.answer == 'ok'
    t, _, logged = turn({'type': 'turn.failed', 'error': {'message': 'unexpected status 401 Unauthorized'}})
    assert t.failed and t.ended and '401' in t.error and logged[-1][1]['final']


@pytest.mark.parametrize('text,kind', [
    ("You've hit your usage limit. Upgrade to Pro or try again in 3 hours.", 'cota'),
    ('unexpected status 401 Unauthorized: Missing bearer or basic authentication in header', 'expirat'),
    ('Not logged in', 'expirat'),
    ("The 'gpt-x' model is not supported when using Codex with a ChatGPT account.", 'model'),
    ('exec_command failed: CreateProcess { message: "Rejected(... rejected: blocked by policy" }', 'sandbox'),
    ('Reconnecting... waiting for network (Connection failed: error sending request)', 'retea'),
    ('ceva necunoscut', 'alta')])
def test_error_texts(text, kind):
    assert friendly(CopilotError(text), 'chatgpt') == CHATGPT_MESSAGES[kind]


# ---- sign-in ----
@pytest.fixture
def account(tmp_path):
    return CodexAccount(REPO, str(tmp_path), FAKE)


def test_sign_in_and_out(account):
    assert account.call(account.status()) == {'conectat': False, 'cont': 'ChatGPT', 'gazda': 'chatgpt.com'}
    account.call(account.begin_login('', 'web', None))
    assert wait_for(lambda: account.login['stare'] == 'gata', 20), account.login
    assert account.call(account.status()) == {'conectat': True, 'cont': 'pilot@example.com', 'gazda': 'chatgpt.com'}
    account.call(account.logout())
    assert not account.call(account.status())['conectat']


def test_sign_in_shows_the_page_and_can_be_cancelled(account, monkeypatch):
    monkeypatch.setenv('FAKE_CODEX_LOGIN', 'asteapta')
    account.env['FAKE_CODEX_LOGIN'] = 'asteapta'
    account.call(account.begin_login('', 'web', None))
    assert wait_for(lambda: account.login['stare'] == 'browser', 20), account.login
    assert account.login['url'].startswith('https://auth.openai.com/oauth/authorize?')
    account.call(account.cancel_login())
    assert account.login == {'stare': 'nimic'}
    assert not wait_for(lambda: account.login['stare'] != 'nimic', 1)


def test_sign_in_refused(account):
    account.env['FAKE_CODEX_LOGIN'] = 'refuz'
    logged = []
    account.log = lambda ev, **kw: logged.append((ev, kw))
    account.call(account.begin_login('', 'web', None))
    assert wait_for(lambda: account.login['stare'] == 'eroare', 20), account.login
    assert account.login['mesaj'] == 'Conectarea a fost refuzată. Încercați din nou.' and 'denied' in account.login['detalii']
    assert logged and logged[0][0] == 'conectare_eroare'


def test_models_fetched_by_codex_right_after_sign_in(account):
    """Before the first question Codex has no models_cache.json yet: the list must still come (`codex debug models`)."""
    assert not os.path.exists(os.path.join(account.home, 'models_cache.json'))
    assert account.call(account.models()) == [{'id': 'gpt-x', 'nume': 'GPT-X'},
                                              {'id': 'gpt-x-luna', 'nume': 'GPT-X-Luna', 'recomandat': True}]


def test_models_from_codex_cache_when_the_fetch_fails(account):
    account.env['FAKE_CODEX_MODELS'] = 'cade'
    assert account.call(account.models()) == []
    os.makedirs(account.home, exist_ok=True)
    with open(os.path.join(account.home, 'models_cache.json'), 'w') as f:
        json.dump({'models': [{'slug': 'a', 'display_name': 'A', 'visibility': 'list'}, {'slug': 'b', 'visibility': 'hide'}]}, f)
    assert account.call(account.models()) == [{'id': 'a', 'nume': 'A'}]


def test_questions_leave_out_what_costs_and_is_not_needed():
    """Sent again at every step of every question: Codex's own tools for apps, plugins, images, waiting, its bundled skills, and
    web search (answers come only from the courses). Measured: −11 % of Luna's fixed prompt."""
    cmd = codex_command('codex.exe', None, 'gpt-x-luna')
    for s in ('features.apps=false', 'features.plugins=false', 'features.image_generation=false', 'features.sleep_tool=false',
              'skills.bundled.enabled=false', 'web_search="disabled"'):
        assert s in LEAN and cmd[cmd.index(s) - 1] == '-c'
    assert cmd[-3:] == ['-m', 'gpt-x-luna', '-']


# ---- the plan's usage: read from Codex, never by asking a question ----
def test_usage_is_read_without_a_question(account):
    u = account.call(account.usage())
    assert u == {'plan': 'plus', 'blocat': False, 'ferestre': [{'fel': '5h', 'procent': 12, 'resetare': 1796247937},
                                                               {'fel': 'saptamana', 'procent': 3, 'resetare': 1796816564}]}
    assert not os.path.exists(os.path.join(account.home, 'apeluri.jsonl'))        # no `codex exec`: nothing was asked
    account.env['FAKE_CODEX_USAGE'] = '[95, 40]'
    assert account.call(account.usage()) == u                                       # reused for USAGE_TTL
    fresh = account.call(account.usage(True))                                       # after a question
    assert [w['procent'] for w in fresh['ferestre']] == [95, 40] and not fresh['blocat']
    account.env['FAKE_CODEX_USAGE'] = '[100, 60]'
    assert account.call(account.usage(True))['blocat']


def test_usage_that_cannot_be_read_is_none_and_journaled(account):
    logged = []
    account.log = lambda ev, **kw: logged.append((ev, kw))
    account.env['FAKE_CODEX_USAGE'] = '"eroare"'
    assert account.call(account.usage()) is None
    assert logged[0][0] == 'consum_eroare' and 'not signed in' in logged[0][1]['eroare']


# ---- the application with the ChatGPT subscription ----
def codex_calls(app):
    with open(os.path.join(app.codex.home, 'apeluri.jsonl'), encoding='utf-8') as f:
        return [json.loads(x) for x in f]


@pytest.fixture
def gpt(server):
    api(server, 'conectare', furnizor='chatgpt')
    assert wait_for(lambda: api(server, 'conectare_stare')['stare'] == 'gata', 20)
    yield server
    api(server, 'setari', furnizor='github')


def journal(app, ev=None):
    import main
    with open(main.log.path, encoding='utf-8') as f:
        lines = [json.loads(x) for x in f]
    return [x for x in lines if ev is None or x['ev'] == ev]


def test_question_goes_to_codex_in_the_course_folder(gpt):
    assert api(gpt, 'stare')['cont'] == 'pilot@example.com'
    ev = chat(gpt, '-Ce e QNH?')
    assert ev[-1]['t'] == 'gata' and ev[-1]['v'].startswith('**QNH** prin Codex.') and 'Ai întrebat: -Ce e QNH?\n' in ev[-1]['v']
    assert {'t': 'pas', 'v': 'Caut în cursuri: „ce e QNH”'} in ev
    c = codex_calls(gpt)[-1]
    assert c['prompt'] == '-Ce e QNH?' and os.path.samefile(c['cwd'], REPO) and not c['resume']
    assert c['env'] == ['CODEX_HOME'] and '-Ce e QNH?' not in c['args']
    conv = api(gpt, 'conversatie', id=ev[0]['id'])
    assert conv['furnizor'] == 'chatgpt' and conv['sesiune_codex']
    chat(gpt, 'Și QFE?', id=ev[0]['id'])
    c = codex_calls(gpt)[-1]
    assert c['resume'] and c['args'][-2] == conv['sesiune_codex'] and c['prompt'] == 'Și QFE?'


def test_light_model_is_the_default_and_usage_reaches_the_page(gpt):
    import main
    path = os.path.join(main.DATA, 'setari.json')
    saved = main.load_json(path, {})
    main.save_json(path, {k: v for k, v in saved.items() if k != 'model_chatgpt'})      # never chosen
    try:
        assert api(gpt, 'stare')['setari']['model_chatgpt'] == 'gpt-6-luna'
        chat(gpt, 'Ce e QNH?')
        assert codex_calls(gpt)[-1]['args'][-3:] == ['-m', 'gpt-6-luna', '-']
    finally:
        main.save_json(path, saved)
    u = api(gpt, 'consum', nou=True)
    assert u['plan'] == 'plus' and [w['fel'] for w in u['ferestre']] == ['5h', 'saptamana']
    assert journal(gpt, 'consum')[-1]['5h'] == 12
    assert api(gpt, 'setari', consum_vazut=['5h-1-50', 7])['consum_vazut'] == ['5h-1-50', '7']
    api(gpt, 'setari', furnizor='github')
    assert api(gpt, 'consum') == {}
    api(gpt, 'setari', furnizor='chatgpt')


def test_changing_subscription_gives_the_text_back(gpt):
    api(gpt, 'setari', furnizor='github')
    cid = chat(gpt, 'Prima întrebare')[0]['id']
    api(gpt, 'setari', furnizor='chatgpt')
    chat(gpt, 'A doua', id=cid)
    c = codex_calls(gpt)[-1]
    assert not c['resume'] and c['prompt'].startswith('<conversatia_anterioara>\nUtilizator: Prima întrebare') and c['prompt'].endswith('Întrebarea de acum: A doua')


def test_lost_codex_session_starts_again(gpt):
    import main
    cid = chat(gpt, 'Unu')[0]['id']
    conv = main.load_json(main.conv_path(cid))
    conv['sesiune_codex'] = '00000000-0000-7000-8000-000000000000'
    main.save_json(main.conv_path(cid), conv)
    ev = chat(gpt, 'Doi', id=cid)
    assert ev[-1]['t'] == 'gata'
    a, b = codex_calls(gpt)[-2:]
    assert a['resume'] and not b['resume'] and 'Utilizator: Unu' in b['prompt']
    assert api(gpt, 'conversatie', id=cid)['sesiune_codex'] != conv['sesiune_codex']


@pytest.mark.parametrize('q,part', [('FARACONT', 'Conectarea la ChatGPT a expirat'), ('LIMITA', 'limita de consum'), ('CADE', 'eroare la ChatGPT')])
def test_failures_reach_the_user_and_the_journal(gpt, q, part):
    ev = chat(gpt, q)
    assert ev[-1]['t'] == 'eroare' and part in ev[-1]['v']
    last = journal(gpt, 'eroare')[-1]
    assert last['furnizor'] == 'chatgpt' and last['mesaj'] == ev[-1]['v'] and last['fel'] in ('expirat', 'cota', 'alta')


def test_missing_codex(gpt):
    old, gpt.codex.exe = gpt.codex.exe, os.path.join(APP, 'nu-exista', 'codex.exe')
    try:
        ev = chat(gpt, 'Ce e QNH?')
    finally:
        gpt.codex.exe = old
    assert ev[-1]['t'] == 'eroare' and 'WinError 2' in journal(gpt, 'eroare')[-1]['detalii']
    assert 'nu-exista' in journal(gpt, 'cli_pornit')[-1]['program']


# ---- the journal ----
def test_journal_tells_the_story_of_a_question(gpt):
    ev = chat(gpt, 'BLOCAT de ce?')
    assert ev[-1]['t'] == 'gata'
    j = journal(gpt)
    i = max(n for n, x in enumerate(j) if x['ev'] == 'intrebare')
    story = [x['ev'] for x in j[i:]]
    assert story[:5] == ['intrebare', 'cli_pornit', 'comanda', 'cli_oprit', 'raspuns'], story
    q, start, cmd, stop, answer = j[i:i + 5]
    assert q['furnizor'] == 'chatgpt' and q['text'] == 'BLOCAT de ce?' and q['conv'] == ev[0]['id'][:8]
    assert start['cli'] == 'codex' and 'sandbox_mode="read-only"' in start['argumente'] and os.path.samefile(start['folder'], REPO)
    assert cmd['cod'] == 1 and 'FileNotFoundError: kb/CAUTARE.md' in cmd['iesire'] and 'kb.py ask' in cmd['comanda']
    assert 'eyJ' not in cmd['iesire'] and '<jwt>' in cmd['iesire']                 # secrets never reach the file
    assert stop['cod'] == 0 and stop['comenzi'] == 1 and answer['surse'] == ['met/10/02'] and answer['ms'] >= 0


def test_journal_has_start_and_course_check(server):
    assert wait_for(lambda: server.kb, 120)
    assert [x['ev'] for x in journal(server)][:1] == ['pornire']
    check = journal(server, 'verificare_cursuri')[-1]
    assert check['ok'] and check['cautare_cod'] == 0 and check['cautare_gaseste'] and check['fisiere_md_kb'] > 100 and check['agents_md'] > 1000


def test_export_writes_one_file(gpt, tmp_path, monkeypatch):
    monkeypatch.setenv('ASISTENT_EXPORT', str(tmp_path))
    chat(gpt, 'Întrebare pentru raport')
    api(gpt, 'jurnal', mesaj='TypeError: x is undefined', unde='app.js:1')
    r = api(gpt, 'jurnal_export')
    assert os.path.dirname(r['fisier']) == str(tmp_path) and r['nume'].startswith('Asistent-jurnal-') and r['nume'].endswith('.txt')
    with open(r['fisier'], encoding='utf-8') as f:
        text = f.read()
    assert text == r['text'] and text.startswith('# Asistent Aeroclubul României: raport de diagnostic')
    lines = [json.loads(x) for x in text.splitlines() if x.startswith('{')]
    now = lines[0]
    assert now['ev'] == 'stare_acum' and now['setari']['furnizor'] == 'chatgpt' and now['cont_chatgpt']['conectat']
    assert now['cursuri']['ok'] and 'cont_github' in now
    assert any(x['ev'] == 'intrebare' and x['text'] == 'Întrebare pentru raport' for x in lines)
    assert any(x['ev'] == 'pagina_eroare' and 'TypeError' in x['mesaj'] for x in lines)
    assert all(x['n'] > 0 and x['run'] and x['t'] for x in lines[1:])


def test_journal_cleans_and_rotates(tmp_path):
    j = Journal(str(tmp_path))
    j('ceva', text='Bearer abcdefghijklmnopqrstuvwxyz012345', url='https://auth.openai.com/x?code=abc123&state=xyz789&ok=1', mare='x' * 5000)
    j('Un text liber')
    with open(j.path, encoding='utf-8') as f:
        a, b = [json.loads(x) for x in f]
    assert 'abcdefghijkl' not in a['text'] and 'abc123' not in a['url'] and 'xyz789' not in a['url'] and 'ok=1' in a['url']
    assert len(a['mare']) < 2100 and (b['ev'], b['text']) == ('nota', 'Un text liber')
    assert clean({'a': [object()]})['a'][0].startswith('<object')
    import journal
    old, journal.LIMIT = journal.LIMIT, 300
    try:
        for i in range(20):
            j('rand', i=i)
    finally:
        journal.LIMIT = old
    assert os.path.exists(j.path + '.vechi')
    tail = [json.loads(x) for x in j.tail(100_000).splitlines()]
    assert tail[-1]['i'] == 19 and [x['n'] for x in tail] == sorted(x['n'] for x in tail)


# ---- the real codex.exe: sandboxed search in the course folder, behind a scripted model ----
class Model:
    """Answers like OpenAI's Responses API: first asks for the course search, then writes the answer."""

    def __init__(self, command):
        self.requests = []
        outer = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers.get('Content-Length') or 0)) or b'{}')
                outer.requests.append(body)
                outputs = [i for i in body.get('input', []) if i.get('type') == 'function_call_output']
                if outputs:
                    done = {'type': 'message', 'id': 'm1', 'role': 'assistant', 'content': [{'type': 'output_text', 'text': 'Gata. *Sursă: met/10/02*'}]}
                else:
                    done = {'type': 'function_call', 'id': 'f1', 'call_id': 'c1', 'name': 'exec_command', 'arguments': json.dumps({'cmd': command})}
                events = [{'type': 'response.created', 'response': {'id': 'r'}}, {'type': 'response.output_item.done', 'output_index': 0, 'item': done},
                          {'type': 'response.completed', 'response': {'id': 'r', 'usage': {'input_tokens': 1, 'input_tokens_details': None, 'output_tokens': 1,
                                                                                         'output_tokens_details': None, 'total_tokens': 2}}}]
                raw = ''.join(f'event: {e["type"]}\ndata: {json.dumps(e)}\n\n' for e in events).encode()
                self.send_response(200)
                self.send_header('Content-Type', 'text/event-stream')
                self.send_header('Content-Length', str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), H)
        self.server.daemon_threads = True
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.provider = ['-c', 'model_provider="test"', '-c', 'model_providers.test={name="test",base_url="http://127.0.0.1:%d/v1",wire_api="responses"}'
                         % self.server.server_address[1], '-c', 'model="gpt-test"']


@pytest.mark.skipif(not os.path.isfile(CODEX), reason='Codex CLI not downloaded (app/build.ps1 fetches it)')
@pytest.mark.parametrize('command,sign', [('python tools/kb.py ask "ce este QNH" -c met', 'met/10/'),
                                          ('Set-Content -Path scris-de-test.txt -Value x; Get-Content AGENTS.md -TotalCount 1', 'curs PPL + manual ICP Savannah')])
def test_real_codex_reads_the_course_folder_and_cannot_write(tmp_path, monkeypatch, command, sign):
    """The search runs inside Codex's read-only sandbox; the folder's AGENTS.md reaches the model; writing is refused."""
    model = Model(command)
    monkeypatch.setenv('CODEX_HOME', str(tmp_path / 'codex'))
    subprocess.run([sys.executable, 'tools/kb.py', 'toc'], cwd=REPO, capture_output=True)
    logged, seen = [], []
    agent = CodexAgent(REPO, str(tmp_path), [CODEX] + model.provider, ambient=True, log=lambda ev, **kw: logged.append((ev, kw)))
    conv = {'mesaje': [{'rol': 'user', 'text': 'Ce este QNH?'}]}
    try:
        answer = agent.chat(conv, 'Ce este QNH?', 'auto', seen.append, threading.Event())
    finally:
        model.server.shutdown()
    assert answer == 'Gata. *Sursă: met/10/02*' and conv['sesiune_codex']
    first, second = model.requests[0], model.requests[-1]
    texts = json.dumps(first['input'], ensure_ascii=False)
    assert 'Bază de cunoștințe aviație' in texts and 'python tools/kb.py ask' in texts            # cunostinte/AGENTS.md, unchanged
    assert first['input'][-1]['content'][0]['text'].strip() == 'Ce este QNH?'                       # the question, unchanged
    output = next(i['output'] for i in second['input'] if i.get('type') == 'function_call_output')
    assert sign in json.dumps(output, ensure_ascii=False), output
    assert not os.path.exists(os.path.join(REPO, 'scris-de-test.txt'))
    ran = [kw for ev, kw in logged if ev == 'comanda']
    assert len(ran) == 1 and command.split()[0] in ran[0]['comanda']
    # The same conversation continues in Codex's own session.
    model2 = Model(command)
    agent.exe = [CODEX] + model2.provider
    conv['mesaje'] += [{'rol': 'assistant', 'text': answer}, {'rol': 'user', 'text': 'Și QFE?'}]
    try:
        agent.chat(conv, 'Și QFE?', 'auto', seen.append, threading.Event())
    finally:
        model2.server.shutdown()
    users = [i['content'][0]['text'].strip() for i in model2.requests[0]['input'] if i.get('role') == 'user' and i.get('content')]
    assert users[-1] == 'Și QFE?' and 'Ce este QNH?' in users


def test_parts_are_separate():
    """Questions and authentication of the ChatGPT side do not reach into each other, nor into the page or the courses."""
    def imports(name):
        with open(os.path.join(APP, name), encoding='utf-8') as f:
            return {line.split()[1] for line in f if line.startswith(('import ', 'from '))}
    assert not imports('codex_agent.py') & {'codex_account', 'auth', 'knowledge', 'library', 'main'}
    assert not imports('codex_account.py') & {'codex_agent', 'agent', 'knowledge', 'library', 'main'}
    assert not imports('journal.py') & {'agent', 'auth', 'codex_agent', 'codex_account', 'main'}


def test_status_text_of_a_quoted_command():
    from agent import activity
    cmd = '"C:\\Windows\\powershell.exe" -NoProfile -Command ' + "'python tools/kb.py show met/10/02'"
    assert activity('shell', {'command': cmd}) == 'Citesc pagina met/10/02'
