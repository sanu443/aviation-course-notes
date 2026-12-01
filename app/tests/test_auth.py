"""Authentication (auth.py) against a scripted GitHub: every way a sign-in can go. No network, no Copilot credits."""
import asyncio
import json
import os
import time
from types import SimpleNamespace as NS

import pytest
from copilot.rpc import AuthLoginMethod, AuthLoginResultStatus as St, AuthLoginStepKind as K, LoginProviderKind

import auth
from auth import Account
from copilot_runtime import environment


class GitHub:
    """What copilot.exe would do; shared by all the clients one account opens."""

    def __init__(self):
        self.steps, self.advances, self.begun, self.cancelled = [], [], [], 0
        self.user, self.others, self.models_error, self.status_errors = None, [], None, 0
        self.after = ('pilot', 'https://github.com')
        self.hold = None            # asyncio.Event: GitHub waits for the person
        self.logout_error, self.clients, self.deleted, self.hold_models = None, 0, [], None

    async def begin(self, request):
        self.begun.append(request)
        return NS(flow_id='f1', step=self.steps.pop(0))

    async def advance(self, request, timeout=None):
        self.advances.append(request.input)
        if self.hold:
            await self.hold.wait()
        step = self.steps.pop(0)
        if step.kind == K.COMPLETED and (not step.result or step.result.status == St.COMPLETED):
            self.user = self.after
        return step

    async def cancel(self, request):
        self.cancelled += 1


class Client:
    def __init__(self, gh):
        self.gh = gh
        gh.clients += 1
        self.rpc = NS(account=NS(logout_current=self.logout_current))

    async def create_session(self, **kw):
        return NS(session_id='s1', rpc=NS(accounts=NS(login=self.gh)))

    async def delete_session(self, sid):
        self.gh.deleted.append(sid)

    async def get_auth_status(self):
        if self.gh.status_errors:
            self.gh.status_errors -= 1
            raise ConnectionError('process exited')
        u = self.gh.user
        return NS(is_authenticated=bool(u), login=u and u[0], host=u and u[1])

    async def list_models(self):
        if self.gh.hold_models:
            await self.gh.hold_models.wait()
        if self.gh.models_error:
            raise RuntimeError(self.gh.models_error)
        return [NS(id='auto', name='Auto'), NS(id='m1', name='M 1')]

    async def logout_current(self):
        if self.gh.logout_error:
            raise RuntimeError(self.gh.logout_error)
        self.gh.user = self.gh.others.pop() if self.gh.others else None

    async def stop(self):
        pass


def step(kind, status=None, **kw):
    return NS(kind=kind, result=NS(status=status, **kw.pop('result', {})) if status else None, **kw)


DONE = step(K.COMPLETED, St.COMPLETED)
WEB = step(K.OPEN_URL, url='https://github.com/login/oauth/authorize?x=1')
CODE = step(K.DEVICE_CODE, verification_uri='https://github.com/login/device', user_code='ABCD-1234')


@pytest.fixture
def acc(tmp_path, monkeypatch):
    monkeypatch.setenv('USERPROFILE', str(tmp_path / 'om'))      # no Copilot CLI account on this computer
    a = Account(str(tmp_path / 'cunostinte'), str(tmp_path), 'copilot.exe', log=lambda m: a.logged.append(m))
    a.logged, a.gh, a.opened = [], GitHub(), []

    async def connect():
        return Client(a.gh)
    a._connect = connect
    yield a
    a.loop.call_soon_threadsafe(a.loop.stop)


def begin(a, *steps, host='github.com', method='web'):
    a.gh.steps = list(steps)
    a.call(a.begin_login(host, method, a.opened.append), 10)


def wait(a, *states):
    end = time.time() + 10
    while a.login['stare'] not in states:
        assert time.time() < end, a.login
        time.sleep(0.01)
    return a.login


def event(a):
    async def make():
        return asyncio.Event()
    return a.call(make())


def test_web_sign_in(acc):
    begin(acc, WEB, DONE)
    assert wait(acc, 'gata', 'eroare')['stare'] == 'gata'
    assert acc.opened == ['https://github.com/login/oauth/authorize?x=1&prompt=select_account']
    r = acc.gh.begun[0]
    assert (r.kind, r.method) == (LoginProviderKind.GIT_HUB, AuthLoginMethod.WEB)
    assert acc.call(acc.status()) == {'conectat': True, 'cont': 'pilot', 'gazda': 'github.com'}
    assert acc.call(acc.models()) == [{'id': 'm1', 'nume': 'M 1'}]
    assert acc.gh.clients >= 2          # a fresh runtime read the saved account
    assert not acc.gh.cancelled


def test_code_sign_in(acc):
    acc.gh.hold = event(acc)
    begin(acc, CODE, DONE, method='cod')
    assert wait(acc, 'cod')['cod'] == 'ABCD-1234' and acc.opened == ['https://github.com/login/device']
    assert acc.gh.begun[0].method == AuthLoginMethod.DEVICE_CODE
    acc.loop.call_soon_threadsafe(acc.gh.hold.set)
    wait(acc, 'gata')


def test_company_address(acc):
    acc.gh.after = ('pilot_firma', 'https://firma.ghe.com')
    begin(acc, step(K.INPUT_REQUIRED, prompt='host'), WEB, DONE, host='firma.ghe.com')
    wait(acc, 'gata')
    assert acc.gh.begun[0].kind == LoginProviderKind.GIT_HUB_ENTERPRISE_CLOUD and acc.gh.advances[0] == 'firma.ghe.com'
    assert acc.call(acc.status())['gazda'] == 'firma.ghe.com'


@pytest.mark.parametrize('yes', [True, False])
def test_plain_text_only_with_consent(acc, yes):
    last = DONE if yes else step(K.COMPLETED, St.DECLINED)
    begin(acc, WEB, step(K.COMPLETED, St.NEEDS_PLAINTEXT_CONSENT), last)
    wait(acc, 'acord')
    acc.answer_consent(yes)
    assert wait(acc, 'gata', 'eroare')['stare'] == ('gata' if yes else 'eroare')
    assert acc.gh.advances[-1] == ('true' if yes else 'false')


def test_one_account_selected_several_never_guessed(acc):
    def choose(n):
        return step(K.COMPLETED, St.NEEDS_ACCOUNT_SELECTION, result={'accounts': [NS(account_id=f'a{i}') for i in range(n)]})
    begin(acc, WEB, choose(1), DONE)
    wait(acc, 'gata')
    assert acc.gh.advances[-1] == 'a0'
    acc.gh.user = None
    begin(acc, WEB, choose(2), DONE)
    assert 'refuzată' in wait(acc, 'eroare')['mesaj'] and acc.gh.user is None


@pytest.mark.parametrize('message,part', [('The device code has expired', 'Codul a expirat'), ('access_denied: denied by user', 'refuzată'),
                                          ('error sending request for url', 'internetul'), ('boom', 'A apărut')])
def test_errors_are_explained_and_flow_released(acc, message, part):
    begin(acc, WEB, step(K.ERROR, message=message))
    assert part in wait(acc, 'eroare')['mesaj']
    time.sleep(0.1)
    assert acc.gh.cancelled == 1
    begin(acc, WEB, DONE)               # and the next attempt works
    wait(acc, 'gata')


def test_wrong_company_address(acc):
    begin(acc, step(K.ERROR, message='error sending request'), host='gresit.ghe.com')
    assert 'gresit.ghe.com' in wait(acc, 'eroare')['mesaj']


def test_cancel(acc):
    acc.gh.hold = event(acc)
    begin(acc, WEB, DONE)
    wait(acc, 'browser')
    acc.call(acc.cancel_login(), 10)
    assert acc.login == {'stare': 'nimic'} and acc.gh.cancelled == 1 and acc.gh.user is None
    acc.call(acc.cancel_login(), 10)    # nothing running: harmless


def test_cancel_after_github_accepted_keeps_the_account_consistent(acc):
    acc.gh.hold_models = event(acc)
    begin(acc, WEB, DONE)
    wait(acc, 'verificare')
    acc.loop.call_later(0.3, lambda: None)
    acc.loop.call_soon_threadsafe(lambda: acc.loop.call_later(0.3, acc.gh.hold_models.set))
    acc.call(acc.cancel_login(), 30)
    assert acc.login['stare'] == 'gata' and acc.call(acc.status())['conectat']


def test_double_click_leaves_one_attempt(acc):
    acc.gh.hold = event(acc)
    acc.gh.steps = [WEB, WEB, DONE]
    futures = [asyncio.run_coroutine_threadsafe(acc.begin_login('github.com', 'web', acc.opened.append), acc.loop) for _ in range(2)]
    for f in futures:
        f.result(10)
    wait(acc, 'browser')
    acc.loop.call_soon_threadsafe(acc.gh.hold.set)
    wait(acc, 'gata')
    assert len(acc.gh.begun) - acc.gh.cancelled <= 1 or len(acc.gh.begun) == 1


def test_account_not_saved(acc):
    acc.gh.after = None
    begin(acc, WEB, DONE)
    assert 'nu a putut fi salvat' in wait(acc, 'eroare')['mesaj']


@pytest.mark.parametrize('err,part', [('403 no Copilot license', 'licență'), ('Copilot CLI policy is off', 'Administratorul'),
                                      ('401 unauthorized', 'expirat')])
def test_account_without_copilot_is_signed_out(acc, err, part):
    acc.gh.models_error = err
    begin(acc, WEB, DONE)
    assert part in wait(acc, 'eroare')['mesaj'] and acc.gh.user is None


@pytest.mark.parametrize('err', ['error sending request', 'rate limit exceeded', 'timeout', 'HTTP 500', 'quota exceeded'])
def test_passing_trouble_does_not_sign_out(acc, err):
    acc.gh.models_error = err
    begin(acc, WEB, DONE)
    wait(acc, 'gata')
    assert acc.gh.user


def test_status_survives_a_dead_helper(acc):
    acc.gh.user, acc.gh.status_errors = ('pilot', 'https://github.com'), 1
    assert acc.call(acc.status(), 10)['conectat']
    acc.gh.status_errors = 2
    with pytest.raises(ConnectionError):
        acc.call(acc.status(), 10)


def test_sign_out(acc):
    acc.gh.user, acc.gh.others = ('a', 'https://github.com'), [('b', 'https://github.com')]
    acc.call(acc.logout(), 10)          # every saved account, not just the current one
    assert acc.gh.user is None and not acc.call(acc.status())['conectat']
    acc.call(acc.logout(), 10)


def test_failed_sign_out_is_reported(acc):
    acc.gh.user, acc.gh.logout_error = ('a', 'https://github.com'), 'vault locked'
    with pytest.raises(RuntimeError, match='vault locked'):
        acc.call(acc.logout(), 10)


def users(*names):
    return [{'host': 'https://github.com', 'login': n} for n in names]


def test_sign_out_leaves_the_cli_token_alone(acc, tmp_path):
    cli = tmp_path / 'om' / '.copilot'
    cli.mkdir(parents=True)
    (cli / 'config.json').write_text('// comentariu\n' + json.dumps({'loggedInUsers': users('Pilot')}), encoding='utf-8')
    os.makedirs(acc.home)
    path = os.path.join(acc.home, 'config.json')
    with open(path, 'w') as f:
        json.dump({'loggedInUsers': users('pilot'), 'lastLoggedInUser': users('pilot')[0], 'altceva': 1}, f)
    acc.gh.user, acc.gh.logout_error = ('pilot', 'https://github.com'), 'must not be called'
    real = acc._forget_account

    def forget(host, login):            # the runtime reads the account from this file
        real(host, login)
        acc.gh.user = None
    acc._forget_account = forget
    acc.call(acc.logout(), 10)
    assert json.load(open(path)) == {'altceva': 1}


def test_unreadable_cli_config_counts_as_shared(acc, tmp_path):
    cli = tmp_path / 'om' / '.copilot'
    cli.mkdir(parents=True)
    (cli / 'config.json').write_text('{stricat')
    assert acc._shared_with_cli('github.com', 'x')


def test_sign_in_and_questions_use_the_same_account(tmp_path, monkeypatch):
    """Same data folder, and no token or account of the computer leaks in."""
    for v in ('GH_TOKEN', 'GITHUB_TOKEN', 'COPILOT_GITHUB_TOKEN', 'GH_HOST', 'COPILOT_HOME', 'COPILOT_MODEL', 'GH_ENTERPRISE_TOKEN'):
        monkeypatch.setenv(v, 'x')
    from agent import Agent
    folder = str(tmp_path / 'cunostinte')
    a, g = Account(folder, str(tmp_path), 'c.exe'), Agent(folder, str(tmp_path), 'c.exe')
    assert a.home == g.home and a.env == environment(g.folder, g.home) and a.env['COPILOT_HOME'] == a.home
    assert not [k for k in a.env if k.upper() in auth.environment.__globals__['TOKEN_VARS'] or k == 'COPILOT_MODEL']
    a.loop.call_soon_threadsafe(a.loop.stop)


def test_parts_are_separate():
    """Knowledge base, questions, authentication and interface do not reach into each other."""
    app = os.path.dirname(os.path.abspath(auth.__file__))

    def source(name):
        with open(os.path.join(app, name), encoding='utf-8') as f:
            return f.read()
    assert 'import auth' not in source('agent.py') and 'from auth' not in source('agent.py') and 'from copilot ' not in source('agent.py')
    assert 'agent' not in [w for line in source('auth.py').splitlines() if line.startswith(('import', 'from')) for w in line.split()]
    assert 'kb' not in source('agent.py').replace('kb.py', '').replace(r'kb\.py', '').split()
    assert not any(x in source('knowledge.py') for x in ('import agent', 'from agent', 'import auth', 'from auth'))
