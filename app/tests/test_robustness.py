"""What must never go wrong for the person using the app: conversations are not lost, a crash leaves a report that can be
sent back, the ChatGPT sign-in is OpenAI's own and cannot be hijacked, the conversation search finds words inside answers.

The sign-in part runs the real codex.exe only for commands that open no browser and send nothing to OpenAI.
Docs: docs/testing/README.md, docs/backend/journal.md, docs/backend/data-and-window.md.
"""
import json
import os
import subprocess
import sys
import threading
import time
import urllib.request
import zipfile
from urllib.parse import parse_qs, urlparse

import pytest

from codex_account import CodexAccount
from codex_runtime import SETTINGS, codex_args, codex_environment
from conftest import APP, REPO, wait_for
from journal import Journal
from test_codex import CODEX, gpt  # noqa: F401  (fixture)
from test_server import api, call, chat

real_codex = pytest.mark.skipif(not os.path.isfile(CODEX), reason='Codex CLI not downloaded (app/build.ps1 fetches it)')


# ---- ChatGPT sign-in with the real codex.exe ------------------------------------------------------------------
# Starting the real `codex login` is NOT tested: Codex opens the default browser on OpenAI's sign-in page, and repeated
# starts get "Too many requests" from OpenAI. Checked by hand on 2026-12-02 (docs/authentication/chatgpt.md).

def test_only_a_chatgpt_sign_in_is_accepted_and_tokens_stay_in_the_app_folder():
    assert 'forced_login_method="chatgpt"' in SETTINGS and 'cli_auth_credentials_store="file"' in SETTINGS
    env = codex_environment(REPO, r'C:\x\codex')
    assert env['CODEX_HOME'] == r'C:\x\codex' and not {'OPENAI_API_KEY', 'CODEX_API_KEY', 'CODEX_ACCESS_TOKEN'} & set(env)


@real_codex
def test_real_codex_refuses_an_api_key(tmp_path):
    """forced_login_method="chatgpt": even by hand, Codex in the app's folder does not accept an API key."""
    home = str(tmp_path / 'codex')
    os.makedirs(home)
    r = subprocess.run(codex_args(CODEX, 'login', '--with-api-key'), input=b'sk-test-0000000000000000000000', capture_output=True,
                       env=codex_environment(REPO, home), cwd=home, timeout=60)
    assert r.returncode != 0, r.stdout
    with open(os.path.join(home, 'auth.json'), encoding='utf-8') if os.path.exists(os.path.join(home, 'auth.json')) else open(os.devnull) as f:
        assert 'sk-test' not in f.read()


@real_codex
def test_real_codex_not_signed_in_status(tmp_path):
    home = str(tmp_path / 'codex')
    os.makedirs(home)
    r = subprocess.run(codex_args(CODEX, 'login', 'status'), capture_output=True, env=codex_environment(REPO, home), cwd=home, timeout=60)
    assert r.returncode != 0 and b'Not logged in' in r.stdout + r.stderr
    assert not CodexAccount(REPO, str(tmp_path), CODEX)._status()['conectat']


def test_tokens_never_reach_the_page_or_the_report(gpt, tmp_path, monkeypatch):  # noqa: F811
    with open(os.path.join(gpt.chatgpt.home, 'auth.json'), encoding='utf-8') as f:
        tokens = json.load(f)['tokens']
    monkeypatch.setenv('ASISTENT_EXPORT', str(tmp_path))
    seen = json.dumps([api(gpt, 'stare'), api(gpt, 'conectare_stare'), api(gpt, 'jurnal_export')['text']])
    for v in tokens.values():
        if isinstance(v, str) and len(v) > 12:
            assert v not in seen
            assert not [part for part in v.split('.') if len(part) > 12 and part in seen]


# ---- crashes leave a report ----------------------------------------------------------------------------------
def test_a_clean_end_is_not_reported_as_a_crash(tmp_path):
    j = Journal(str(tmp_path))
    j.start_run()
    assert os.path.exists(j.marker)
    j.end_run()
    j2 = Journal(str(tmp_path))
    j2.start_run()
    assert j2.previous is None
    j2.end_run()


def test_journal_moves_from_the_old_place(tmp_path):
    with open(tmp_path / 'jurnal.jsonl', 'w', encoding='utf-8') as f:
        f.write('{"ev": "vechi"}\n')
    j = Journal(str(tmp_path))
    assert j.folder == str(tmp_path / 'jurnal') and not os.path.exists(tmp_path / 'jurnal.jsonl')
    assert '"vechi"' in j.tail()


CRASH = r'''
import sys, threading, faulthandler
sys.path.insert(0, sys.argv[1])
from journal import Journal
j = Journal(sys.argv[2]); j.start_run(program='test')
j('inainte')
if sys.argv[3] == 'fir':
    threading.Thread(target=lambda: 1 / 0, name='fir-test').start()
    import time; time.sleep(1)
    raise RuntimeError('in firul principal')
faulthandler._sigsegv()
'''


@pytest.mark.parametrize('how', ['nativ', 'fir'])
def test_crash_is_journaled_and_reported_at_the_next_start(tmp_path, how):
    """A hard crash of Python itself (access violation), or uncaught errors in a thread and in the main thread."""
    r = subprocess.run([sys.executable, '-c', CRASH, APP, str(tmp_path), how], capture_output=True, timeout=60)
    assert r.returncode != 0
    j = Journal(str(tmp_path))
    j.start_run()
    try:
        assert j.previous and j.previous['run']
        events = [json.loads(x) for x in j.tail().splitlines()]
        names = [e['ev'] for e in events]
        assert names.index('inainte') < names.index('inchidere_neasteptata')
        if how == 'nativ':
            assert 'Windows fatal exception' in j.previous['cadere_python'] or 'Fatal Python error' in j.previous['cadere_python']
            report = j.export({'x': 1})
            assert '"nume": "cadere-python.vechi.txt"' in report
        else:
            errors = [e for e in events if e['ev'] == 'exceptie_neprinsa']
            assert {e['fir'] for e in errors} == {'fir-test', 'principal'}
            assert any('ZeroDivisionError' in e['eroare'] for e in errors) and any('in firul principal' in e['eroare'] for e in errors)
    finally:
        j.end_run()


def _start_server(data, **env):
    e = {**os.environ, 'ASISTENT_DATE': data, 'ASISTENT_CODEX': os.path.join(data, 'lipsa.exe'),
         'PYTHONPATH': os.path.join(APP, '.venv', 'Lib', 'site-packages'), **env}      # the Copilot SDK, as in conftest
    p = subprocess.Popen([sys.executable, os.path.join(APP, 'main.py'), '--server'], env=e, stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL, cwd=APP)
    url = p.stdout.readline().decode().strip()
    assert url.startswith('http://127.0.0.1:'), url
    u = urlparse(url)

    class Remote:
        port, key = u.port, parse_qs(u.query)['k'][0]
        proc = p
    assert wait_for(lambda: call(Remote, '/api/conversatii', {})[0] == 200, 60)        # loaded (stare also needs an account)
    return Remote


def test_killed_program_keeps_every_conversation_and_offers_the_report(tmp_path):
    """The program is killed (as by Task Manager or a power cut) while it saves: nothing saved before is lost, the next
    start says so once and the report can be saved."""
    data = str(tmp_path)
    convs = os.path.join(data, 'conversatii')
    os.makedirs(convs)
    ids = [f'{i:032x}' for i in range(1, 41)]
    for i, cid in enumerate(ids):
        with open(os.path.join(convs, cid + '.json'), 'w', encoding='utf-8') as f:
            json.dump({'id': cid, 'titlu': f'Conversația {i}', 'data': 1000 + i, 'sesiune': 'x',
                       'mesaje': [{'rol': 'user', 'text': 'QNH?'}, {'rol': 'assistant', 'text': 'Presiunea redusă la nivelul mării ' * 50}]}, f)
    app = _start_server(data)
    stop = threading.Event()

    def rename():
        n = 0
        while not stop.is_set():
            n += 1
            try:
                call(app, '/api/redenumire', {'id': ids[n % len(ids)], 'titlu': f'Nume nou {n}'})
            except OSError:
                return
    workers = [threading.Thread(target=rename, daemon=True) for _ in range(4)]
    for w in workers:
        w.start()
    time.sleep(1.5)
    subprocess.run(['taskkill', '/F', '/PID', str(app.proc.pid)], capture_output=True)
    stop.set()
    app.proc.wait(10)
    for cid in ids:         # every file whole
        with open(os.path.join(convs, cid + '.json'), encoding='utf-8') as f:
            c = json.load(f)
        assert c['id'] == cid and len(c['mesaje']) == 2
    app = _start_server(data, ASISTENT_EXPORT=data)
    try:
        assert json.loads(call(app, '/api/stare', {})[1])['cadere'] is True
        listed = json.loads(call(app, '/api/conversatii', {})[1])
        assert sorted(c['id'] for c in listed) == sorted(ids)
        report = json.loads(call(app, '/api/jurnal_export', {})[1])
        assert os.path.isfile(report['fisier']) and '"ev": "inchidere_neasteptata"' in report['text']
        call(app, '/api/cadere_vazuta', {})
        assert json.loads(call(app, '/api/stare', {})[1])['cadere'] is False
        assert os.listdir(os.path.join(data, 'copii-conversatii'))            # the day's copy of the conversations
    finally:
        subprocess.run(['taskkill', '/F', '/PID', str(app.proc.pid)], capture_output=True)


# ---- conversations are not lost ------------------------------------------------------------------------------
def test_unreadable_conversation_is_kept_aside_never_overwritten(server):
    import main
    cid = 'ab' * 16
    path = main.conv_path(cid)
    with open(path, 'w', encoding='utf-8') as f:
        f.write('{"id": "' + cid + '", "mesaje": [ trunchiat')
    assert cid not in [c['id'] for c in api(server, 'conversatii')]
    chat(server, 'Ce este QNH?', id=cid)
    aside = [f for f in os.listdir(main.CONVS) if f.startswith(cid + '.json.deteriorat-')]
    assert len(aside) == 1
    with open(os.path.join(main.CONVS, aside[0]), encoding='utf-8') as f:
        assert 'trunchiat' in f.read()
    api(server, 'stergere', id=cid)


def test_daily_copy_of_the_conversations(tmp_path, monkeypatch):
    import main
    convs, backups = tmp_path / 'c', tmp_path / 'b'
    convs.mkdir()
    (convs / ('a' * 32 + '.json')).write_text('{"id": "x"}', encoding='utf-8')
    monkeypatch.setattr(main, 'CONVS', str(convs))
    monkeypatch.setattr(main, 'BACKUPS', str(backups))
    for day in range(1, 11):
        assert main.backup_conversations(f'202612{day:02d}')
        assert main.backup_conversations(f'202612{day:02d}') is None          # once a day
    kept = sorted(os.listdir(backups))
    assert kept == [f'conversatii-202612{d:02d}.zip' for d in range(4, 11)]
    with zipfile.ZipFile(backups / kept[-1]) as z:
        assert z.read('a' * 32 + '.json') == b'{"id": "x"}'


def test_save_is_atomic(tmp_path):
    import main
    p = str(tmp_path / 'x.json')
    main.save_json(p, {'a': 1})
    real_dump = json.dump

    def broken(*a, **k):
        raise OSError('disc plin')
    json.dump = broken
    try:
        with pytest.raises(OSError):
            main.save_json(p, {'a': 2})
    finally:
        json.dump = real_dump
    assert main.load_json(p) == {'a': 1}


# ---- search in conversations ---------------------------------------------------------------------------------
def test_search_finds_words_inside_the_answers(server):
    a = chat(server, 'Prima întrebare despre vreme')[0]['id']
    import main
    path = main.conv_path(a)
    c = main.load_json(path)
    c['mesaje'][-1]['text'] = 'Givrajul apare când avionul zboară prin nori cu picături suprarăcite. (met/12/01)'
    main.save_json(path, c)
    try:
        def found(text):
            return {x['id']: x for x in api(server, 'conversatii', text=text)}
        assert a in found('suprarăcite') and a in found('SUPRARACITE') and a in found('givraj nori')
        assert 'suprarăcite' in found('suprarăcite')[a]['fragment']
        assert a not in found('givraj furtună')                                # every word must be there
        assert a in found('vreme') and 'fragment' not in found('vreme')[a]      # in the title: no fragment needed
        assert len(api(server, 'conversatii')) >= len(found('vreme'))
    finally:
        api(server, 'stergere', id=a)


def test_unreadable_file_does_not_break_the_list(server):
    import main
    bad = os.path.join(main.CONVS, 'cd' * 16 + '.json')
    with open(bad, 'w', encoding='utf-8') as f:
        f.write('nu e json')
    try:
        assert isinstance(api(server, 'conversatii'), list) and isinstance(api(server, 'conversatii', text='qnh'), list)
    finally:
        os.remove(bad)
