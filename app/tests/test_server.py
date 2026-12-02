"""HTTP interface: access rules, chat streaming, conversations, stop, errors. Uses the scripted CLI."""
import http.client
import json
import os
import re
import threading
import time

import pytest

from conftest import REPO, wait_for


def call(app, path, body=None, method=None, cookie=True, host=None, ctype='application/json'):
    c = http.client.HTTPConnection('127.0.0.1', app.port, timeout=60)
    headers = {'Host': host or f'127.0.0.1:{app.port}', 'Content-Type': ctype}
    if cookie:
        headers['Cookie'] = f'cheie{app.port}={app.key}'
    c.request(method or ('GET' if body is None else 'POST'), path, json.dumps(body) if body is not None else None, headers)
    r = c.getresponse()
    data = r.read()
    return r.status, data, r


def api(app, name, **body):
    status, data, _ = call(app, '/api/' + name, body)
    assert status == 200, (status, data)
    return json.loads(data)


def chat(app, text, **kw):
    status, data, _ = call(app, '/api/chat', {'text': text, **kw})
    assert status == 200, data
    return [json.loads(x) for x in data.decode().splitlines()]


def calls(app):
    with open(os.path.join(app.agent.home, 'apeluri.jsonl'), encoding='utf-8') as f:
        return [json.loads(x) for x in f]


# ---- access ----
def test_needs_key(server):
    assert call(server, '/', cookie=False)[0] == 403
    assert call(server, '/?k=gresit', cookie=False)[0] == 403
    assert call(server, '/app.js', cookie=False)[0] == 403
    assert call(server, '/api/stare', {}, cookie=False)[0] == 403
    status, _, r = call(server, f'/?k={server.key}', cookie=False)
    assert status == 200 and 'HttpOnly' in r.headers['Set-Cookie'] and "default-src 'self'" in r.headers['Content-Security-Policy']


def test_other_host_and_type_refused(server):
    assert call(server, '/app.js', host='evil.example')[0] == 403
    assert call(server, '/api/stare', {}, ctype='text/plain')[0] == 403


@pytest.mark.parametrize('path', ['/../main.py', '/..%2fmain.py', '/%2e%2e/main.py', '/..\\main.py', '/fig/../x', '/fig/zzzzzzzz',
                                  '/fig/00000000', '/nimic', '/api/stare', '/vendor', '//etc/passwd', '/C:/Windows/win.ini'])
def test_no_file_outside_web(server, path):
    assert call(server, path)[0] in (403, 404)


@pytest.mark.parametrize('name', ['nimic', '__init__', 'chat/../stare', 'Chat', ''])
def test_unknown_api(server, name):
    assert call(server, '/api/' + name, {})[0] == 404


def test_bad_json_does_not_break(server):
    c = http.client.HTTPConnection('127.0.0.1', server.port, timeout=10)
    c.request('POST', '/api/stare', '{nu', {'Host': f'127.0.0.1:{server.port}', 'Content-Type': 'application/json',
                                           'Cookie': f'cheie{server.port}={server.key}'})
    assert c.getresponse().status == 500
    assert api(server, 'stare')['pornit']


def test_static_files(server):
    for p in ('/', '/app.js', '/style.css', '/icon.png', '/vendor/katex.min.js', '/vendor/marked.umd.js', '/vendor/purify.min.js'):
        assert call(server, p)[0] == 200, p
    fid = next(iter(server.k.figures))
    status, data, _ = call(server, '/fig/' + fid)
    assert status == 200 and data[:2] == b'\xff\xd8'


# ---- chat ----
def test_answer_and_cli_call(server):
    ev = chat(server, 'Ce este QNH? „ăîșț” "x" %PATH% & | > y')
    assert ev[0]['t'] == 'id' and ev[-1]['t'] == 'gata' and not ev[-1]['oprit']
    assert 'Ai întrebat: Ce este QNH? „ăîșț” "x" %PATH% & | > y' in ev[-1]['v']
    assert {'t': 'pas', 'v': 'Caut în cursuri: „ce e QNH”'} in ev
    c = calls(server)[-1]
    assert os.path.samefile(c['cwd'], REPO)
    assert c['env'] == []
    path = c['path'].lower().split(os.pathsep)
    assert path[0].endswith('\\python') and all(p.startswith(os.environ['SystemRoot'].lower()) for p in path[1:])


def test_tokens_hidden(server, monkeypatch):
    monkeypatch.setenv('GH_TOKEN', 'x')
    monkeypatch.setenv('COPILOT_GITHUB_TOKEN', 'x')
    chat(server, 'salut')
    assert calls(server)[-1]['env'] == []


def test_conversation_keeps_session_and_history(server):
    ev = chat(server, 'prima')
    cid = ev[0]['id']
    chat(server, 'a doua', id=cid)
    a, b = calls(server)[-2:]
    assert a['args'][a['args'].index('--session-id') + 1] == b['args'][b['args'].index('--session-id') + 1]
    assert b['args'][0] == '--prompt=a doua'
    c = api(server, 'conversatie', id=cid)
    assert [m['rol'] for m in c['mesaje']] == ['user', 'assistant'] * 2 and c['titlu'] == 'prima' and not c['lucru']


def test_lost_session_gets_transcript(server):
    import shutil
    ev = chat(server, 'prima')
    cid = ev[0]['id']
    shutil.rmtree(os.path.join(server.agent.home, 'session-state', api(server, 'conversatie', id=cid)['sesiune']))
    chat(server, 'a doua', id=cid)
    p = calls(server)[-1]['args'][0]
    assert '<conversatia_anterioara>' in p and 'Utilizator: prima' in p and p.endswith('Întrebarea de acum: a doua')


@pytest.mark.parametrize('q,part', [('EROARE', 'Modelul ales'), ('FARACONT', 'expirat'), ('CADE', 'eroare'), ('GOL', 'eroare')])
def test_failures_reach_the_user(server, q, part):
    ev = chat(server, q)
    assert ev[-1]['t'] == 'eroare' and part in ev[-1]['v'], ev[-1]
    cid = ev[0]['id']
    assert [m['rol'] for m in api(server, 'conversatie', id=cid)['mesaje']] == ['user']
    ev = chat(server, 'acum merge', id=cid, repeta=True)
    assert ev[-1]['t'] == 'gata'
    assert [m['text'] for m in api(server, 'conversatie', id=cid)['mesaje']][0] == 'acum merge'


def test_missing_cli(server):
    good, server.agent.exe = server.agent.exe, [r'C:\nu\exista.exe']
    try:
        assert chat(server, 'x')[-1]['t'] == 'eroare'
    finally:
        server.agent.exe = good
    assert chat(server, 'x')[-1]['t'] == 'gata'


def test_stop(server):
    import uuid
    cid, res = uuid.uuid4().hex, []
    t = threading.Thread(target=lambda: res.extend(chat(server, 'LENT', id=cid)))
    t.start()
    assert wait_for(lambda: cid in server.running and server.agent._procs)
    time.sleep(2)
    assert api(server, 'conversatie', id=cid)['lucru']
    proc = next(iter(server.agent._procs))
    start = time.time()
    api(server, 'opreste', id=cid)
    t.join(10)
    assert time.time() - start < 6 and res[-1]['t'] == 'gata' and res[-1]['oprit'] and res[-1]['v'].startswith('rând')
    assert proc.poll() is not None and not server.agent._procs and cid not in server.running
    assert chat(server, 'continuă', id=cid)[-1]['t'] == 'gata'


def test_second_question_refused_while_busy(server):
    import uuid
    cid = uuid.uuid4().hex
    t = threading.Thread(target=lambda: chat(server, 'LENT', id=cid))
    t.start()
    assert wait_for(lambda: cid in server.running)
    assert call(server, '/api/chat', {'text': 'alta', 'id': cid})[0] == 409
    assert chat(server, 'altă conversație')[-1]['t'] == 'gata'
    api(server, 'opreste', id=cid)
    t.join(10)


def test_window_closed_answer_still_saved(server):
    import uuid
    cid = uuid.uuid4().hex
    c = http.client.HTTPConnection('127.0.0.1', server.port)
    c.request('POST', '/api/chat', json.dumps({'text': 'salut', 'id': cid}),
              {'Host': f'127.0.0.1:{server.port}', 'Content-Type': 'application/json', 'Cookie': f'cheie{server.port}={server.key}'})
    c.getresponse().read(5)
    c.close()
    assert wait_for(lambda: len(api(server, 'conversatie', id=cid).get('mesaje', [])) == 2)


def test_empty_and_bad_ids(server):
    assert call(server, '/api/chat', {'text': '  '})[0] == 409
    assert call(server, '/api/chat', {'text': 'x', 'id': '../../x'})[0] == 500
    assert call(server, '/api/conversatie', {'id': '../setari'})[0] == 500


def test_rename_list_delete(server):
    cid = chat(server, 'de șters')[0]['id']
    api(server, 'redenumire', id=cid, titlu='  Nume nou  ')
    assert next(c for c in api(server, 'conversatii') if c['id'] == cid)['titlu'] == 'Nume nou'
    api(server, 'redenumire', id=cid, titlu='   ')
    assert api(server, 'conversatie', id=cid)['titlu'] == 'Nume nou'
    api(server, 'stergere', id=cid)
    assert cid not in [c['id'] for c in api(server, 'conversatii')]
    api(server, 'stergere', id=cid)


def test_delete_while_answering(server):
    import uuid
    cid = uuid.uuid4().hex
    t = threading.Thread(target=lambda: chat(server, 'LENT', id=cid))
    t.start()
    assert wait_for(lambda: server.agent._procs)
    api(server, 'stergere', id=cid)
    t.join(10)
    assert not t.is_alive() and cid not in [c['id'] for c in api(server, 'conversatii')]


def test_settings(server):
    assert api(server, 'setari', model='model-a', altceva='x')['model'] == 'model-a'
    chat(server, 'x')
    assert calls(server)[-1]['args'][-2:] == ['--model', 'model-a']
    api(server, 'setari', model='auto')
    chat(server, 'x')
    assert '--model' not in calls(server)[-1]['args']


def test_corrupt_files_are_tolerated(server):
    import main
    for name, text in (('f' * 32, '{stricat'), ('e' * 32, '[]'), ('d' * 32, '{}')):
        with open(os.path.join(main.CONVS, name + '.json'), 'w') as f:
            f.write(text)
    assert isinstance(api(server, 'conversatii'), list)
    for name in ('f', 'e', 'd'):
        os.remove(os.path.join(main.CONVS, name * 32 + '.json'))


def test_quiz_page_figures(server):
    assert [s['nume'] for s in api(server, 'chestionar')] == ['Oficiale din 2021', 'Teste de la Aerodrom Barza']
    assert 'QNH' in api(server, 'pagina', adresa='met/10/02')['text'] and api(server, 'pagina', adresa='x') == {}
    assert api(server, 'figuri', adrese=['nav/p1-04/05'], text='busola') and api(server, 'figuri') == []


ANSWER = ('„Erorile cauzate de accelerații sunt maxime atunci când aeronava se deplasează pe capurile magnetice est (090) '
          'sau vest (270) și zero atunci când se afla pe capurile magnetice nord (360) sau sud (180).” (nav/p1-04/05)')


def test_sources_name_the_page_and_its_paragraphs(server):
    s = api(server, 'surse', adrese=['nav/p1-04/05', 'chest/05/01', 'x'], text=ANSWER)
    assert len(s) == 1 and s[0]['curs'] == 'Navigație' and s[0]['capitol'].startswith('4.') and s[0]['evidentiate']
    p = api(server, 'pagina', adresa='nav/p1-04/05', text=ANSWER)
    blocks = re.split(r'\n\s*\n', p['text'])
    assert [i for i in p['evidentiate'] if 'sunt maxime' in blocks[i]] == p['evidentiate'][:1]
    assert 'evidentiate' not in api(server, 'pagina', adresa='nav/p1-04/05') and api(server, 'surse') == []


def test_bad_company_address(server):
    for bad in ('evil.com', 'x.ghe.com.evil.com', 'a b.ghe.com'):
        assert api(server, 'conectare', gazda=bad)['stare'] == 'eroare'
