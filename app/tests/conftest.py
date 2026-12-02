import os
import sys
import tempfile
import threading
import time
from http.server import ThreadingHTTPServer

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)
REPO = os.path.join(os.path.dirname(APP), 'cunostinte')         # the course folder
sys.path.insert(0, APP)
sys.path.insert(1, os.path.join(APP, '.venv', 'Lib', 'site-packages'))     # the Copilot SDK of the build environment
os.environ['ASISTENT_DATE'] = tempfile.mkdtemp(prefix='asistent-test-')
BUILT = os.path.join(APP, 'build', 'AsistentPPL')
EXE = os.path.join(APP, 'dist', 'Asistent-Aeroclubul-Romaniei.exe')


def pytest_addoption(parser):
    parser.addoption('--live', action='store_true', help='also ask real questions (uses Copilot credits of the signed-in account)')
    parser.addoption('--model', default='gpt-6-luna', help='ChatGPT model of the live ChatGPT tests (auto = the account default)')


def pytest_collection_modifyitems(config, items):
    if not config.getoption('--live'):
        for i in items:
            if 'live' in i.keywords:
                i.add_marker(pytest.mark.skip(reason='needs --live'))


def pytest_configure(config):
    config.addinivalue_line('markers', 'live: real Copilot requests')


@pytest.fixture(scope='session')
def server():
    """The real server and page, with a scripted Copilot CLI and account."""
    import main
    app = main.Handler.app = main.App()
    assert app.ready.wait(60), app.fatal
    app.agent.exe = [sys.executable, os.path.join(HERE, 'fake_copilot.py')]
    app.codex.exe = app.chatgpt.exe = [sys.executable, os.path.join(HERE, 'fake_codex.py')]      # ChatGPT plan
    app.signed_in = True

    async def status():
        return {'conectat': app.signed_in, 'cont': 'pilot-test' if app.signed_in else None, 'gazda': 'github.com'}

    async def models():
        return [{'id': 'model-a', 'nume': 'Model A'}]

    async def logout():
        app.signed_in = False

    async def forget(sid):
        pass
    a = app.account
    a.status, a.models, a.logout, a.forget_session = status, models, logout, forget
    httpd = ThreadingHTTPServer(('127.0.0.1', 0), main.Handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    app.port = httpd.server_address[1]
    app.url = f'http://127.0.0.1:{app.port}/?k={app.key}'
    yield app
    httpd.shutdown()


def wait_for(cond, seconds=10):
    end = time.time() + seconds
    while time.time() < end:
        if cond():
            return True
        time.sleep(0.05)
    return False
