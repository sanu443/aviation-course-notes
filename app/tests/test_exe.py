"""The file given to people, "Asistent-Aeroclubul-Romaniei.exe", started as on a computer that has only Windows.

The window is the real one (WebView2); the test looks inside it through its debugging port. With --live it also asks a question.
"""
import json
import os
import re
import shutil
import socket
import subprocess
import time
import urllib.request

import pytest
from playwright.sync_api import expect, sync_playwright

from conftest import APP, EXE
from test_package import APP_HOME, clean_env

ROOT = os.path.join(os.environ['LOCALAPPDATA'], 'AsistentPPL', 'program')
SHOTS = os.path.join(APP, 'build', 'capturi')


def version():
    with open(os.path.join(APP, 'build', 'version.txt')) as f:
        return f.read().strip()


def processes(needle):
    """(pid, name, command line) of processes whose command line contains the text."""
    cmd = ("Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*" + needle.replace("'", "''") + "*' -and $_.ProcessId -ne $PID } | "
           "ForEach-Object { \"$($_.ProcessId)|$($_.Name)|$($_.CommandLine)\" }")
    out = subprocess.run(['powershell', '-NoProfile', '-Command', cmd], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout
    return [x.split('|', 2) for x in out.splitlines() if x.count('|') >= 2]


def windows(title):
    import ctypes
    from ctypes import wintypes
    found, u = [], ctypes.windll.user32

    def each(h, _):
        buf = ctypes.create_unicode_buffer(300)
        u.GetWindowTextW(h, buf, 300)
        if u.IsWindowVisible(h) and buf.value == title:
            pid = wintypes.DWORD()
            u.GetWindowThreadProcessId(h, ctypes.byref(pid))
            found.append((h, pid.value))
        return True
    u.EnumWindows(ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)(each), 0)
    return found


class Running:
    def __init__(self, data, **extra):
        self.data = data
        with socket.socket() as s:
            s.bind(('127.0.0.1', 0))
            self.port = s.getsockname()[1]
        self.env = clean_env(ASISTENT_DATE=data, ASISTENT_DEPANARE=str(self.port), **extra)
        # first start: the launcher unpacks and shows its own small window; it ends when the program is started
        before = {h for h, _ in windows('Asistent Aeroclubul României')}
        self.launcher = subprocess.run([EXE], env=self.env, cwd=os.environ['SystemRoot'], timeout=300)
        end = time.time() + 90
        self.hwnd = self.pid = None
        while time.time() < end and not self.hwnd:
            new = [w for w in windows('Asistent Aeroclubul României') if w[0] not in before]
            if new:
                self.hwnd, self.pid = new[0]
            time.sleep(0.3)
        assert self.hwnd, 'no window'
        while time.time() < end:
            try:
                urllib.request.urlopen(f'http://127.0.0.1:{self.port}/json/version', timeout=2).read()
                return
            except OSError:
                time.sleep(0.3)
        raise AssertionError('no debugging port')

    def children(self):
        return [p for p in processes(os.path.join(ROOT, version())) if p[1].lower() in ('copilot.exe', 'python.exe')]

    def close(self):
        import ctypes
        ctypes.windll.user32.PostMessageW(self.hwnd, 0x10, 0, 0)      # WM_CLOSE, as the X button
        end = time.time() + 40
        while time.time() < end and self.alive():
            time.sleep(0.5)
        return not self.alive()

    def alive(self):
        out = subprocess.run(['tasklist', '/FI', f'PID eq {self.pid}'], capture_output=True, text=True, errors='replace').stdout
        return str(self.pid) in out


@pytest.fixture(scope='module')
def pw():
    with sync_playwright() as p:
        yield p


@pytest.fixture
def start(tmp_path, pw):
    apps = []

    def go(account=True, name='date', **extra):
        data = str(tmp_path / name)
        if account:
            os.makedirs(os.path.join(data, 'copilot'), exist_ok=True)
            shutil.copy(os.path.join(APP_HOME, 'config.json'), os.path.join(data, 'copilot'))
        app = Running(data, **extra)
        apps.append(app)
        app.browser = pw.chromium.connect_over_cdp(f'http://127.0.0.1:{app.port}')
        app.errors, end = [], time.time() + 60
        while time.time() < end:        # the window is visible a moment before the page is opened in it
            pages = [p for c in app.browser.contexts for p in c.pages if '127.0.0.1' in p.url]
            if pages:
                break
            pw_wait(app)
        app.page = pages[0]
        app.page.on('pageerror', lambda e: app.errors.append(str(e)))
        return app
    yield go
    for a in apps:
        assert a.errors == []
        if a.alive():
            a.close()


def pw_wait(app):
    for c in app.browser.contexts:
        if c.pages:
            return c.pages[0].wait_for_timeout(300)
    time.sleep(0.3)


def shot(page, name):
    os.makedirs(SHOTS, exist_ok=True)
    page.screenshot(path=os.path.join(SHOTS, name + '.png'))


def test_file_identity():
    out = subprocess.run(['powershell', '-NoProfile', '-Command', '[Console]::OutputEncoding=[Text.Encoding]::UTF8; (Get-Item "' + EXE + '").VersionInfo | ConvertTo-Json'],
                         capture_output=True).stdout.decode('utf-8')
    assert json.loads(out)['ProductName'] == 'Asistent Aeroclubul României'


def test_without_account_shows_sign_in(start):
    app = start(account=False)
    expect(app.page.locator('#conectare')).to_be_visible(timeout=90000)
    assert app.page.title() == 'Asistent Aeroclubul României'
    shot(app.page, 'exe-conectare')
    assert app.close()


def test_installed_files_match_the_build(start):
    from test_package import BUILT, digest
    inst = os.path.join(ROOT, version())
    assert os.path.isfile(os.path.join(inst, 'complet.txt'))
    a = {os.path.relpath(os.path.join(b, f), BUILT): digest(os.path.join(b, f)) for b, _, fs in os.walk(BUILT) for f in fs}
    b = {os.path.relpath(os.path.join(b, f), inst): digest(os.path.join(b, f)) for b, _, fs in os.walk(inst) for f in fs}
    b.pop('complet.txt')
    assert a == b


def test_window_and_sections(start):
    app = start()
    p = app.page
    expect(p.locator('#app')).to_be_visible(timeout=90000)
    assert p.locator('#gol button').count() == 0
    expect(p.locator('#s-model option').nth(1)).to_be_attached(timeout=60000)
    p.get_by_role('button', name='Chestionar', exact=True).click()
    assert p.locator('#q-surse button').all_inner_texts() == ['Oficiale din 2021 (170)', 'Teste de la Aerodrom Barza (297)']
    p.get_by_role('tab', name='Barza').click()
    expect(p.locator('.q-cat')).to_have_count(9)
    p.locator('.q-cat summary').first.click()
    expect(p.locator('.q')).to_have_count(57)
    shot(p, 'exe-chestionar')
    names = {x[1].lower() for x in app.children()}
    assert names == {'copilot.exe'}
    assert app.close()
    time.sleep(1)
    assert app.children() == []                     # nothing left running
    log = os.path.join(app.data, 'jurnal.txt')
    assert not os.path.exists(log), open(log, encoding='utf-8').read()


def test_started_twice(start):
    a, b = start(name='unu'), start(name='doi')
    for x in (a, b):
        expect(x.page.locator('#app')).to_be_visible(timeout=90000)
    assert a.close()
    expect(b.page.locator('#app')).to_be_visible()
    b.page.get_by_role('button', name='Chestionar', exact=True).click()
    expect(b.page.locator('.q-cat')).to_have_count(9)
    assert b.close()


def test_second_start_shows_the_open_window(start):
    a = start()
    expect(a.page.locator('#app')).to_be_visible(timeout=90000)
    import ctypes
    ctypes.windll.user32.ShowWindow(a.hwnd, 6)          # minimised
    assert subprocess.run([EXE], env=clean_env(ASISTENT_DATE=a.data), timeout=120).returncode == 0
    end = time.time() + 30
    while time.time() < end and (ctypes.windll.user32.IsIconic(a.hwnd) or len(mine()) > 1):
        time.sleep(0.5)
    assert not ctypes.windll.user32.IsIconic(a.hwnd) and len(mine()) == 1
    assert len(windows('Asistent Aeroclubul României')) == 1
    assert a.close()


def test_closed_while_starting_then_started_again(start):
    a = start()
    assert a.close()
    b = start()
    expect(b.page.locator('#app')).to_be_visible(timeout=90000)
    assert b.close() and mine() == []


@pytest.mark.parametrize('n', range(10))
def test_start_and_close_many_times(start, n):
    a = start()
    expect(a.page.locator('#app')).to_be_visible(timeout=90000)
    assert a.close() and mine() == []


def mine():
    return [p for p in processes(os.path.join(ROOT, version())) if p[1] == 'AsistentPPL.exe']


def test_computer_without_webview2(start):
    """Falls back to an Edge window without address bar; closing it ends the program."""
    app = start(ASISTENT_FARA_WEBVIEW2='1')
    expect(app.page.locator('#app')).to_be_visible(timeout=90000)
    app.page.get_by_role('button', name='Chestionar', exact=True).click()
    expect(app.page.locator('.q-cat')).to_have_count(9)
    app.close()
    end = time.time() + 40
    while time.time() < end and processes(os.path.join(ROOT, version())):
        time.sleep(1)
    assert processes(os.path.join(ROOT, version())) == []


@pytest.mark.live
def test_real_question_in_the_window(start):
    app = start()
    p = app.page
    expect(p.locator('#app')).to_be_visible(timeout=90000)
    p.locator('#i-text').fill('Ce este QNH? Răspunde scurt.')
    p.keyboard.press('Enter')
    expect(p.locator('.pasi')).to_contain_text('Caut', timeout=90000)
    expect(p.locator('#b-opreste')).to_be_hidden(timeout=180000)
    assert p.locator('.msg .error').count() == 0, p.locator('.msg').last.inner_text()
    assert 'QNH' in p.locator('.msg .text').inner_text()
    assert p.locator('.sursa').count() >= 1
    p.locator('.sursa').first.click()
    expect(p.locator('#panou-text')).not_to_be_empty()
    shot(p, 'exe-raspuns')
    p.locator('#b-panou').click()
    p.locator('#i-text').fill('Și QFE? Pe scurt, față de ce ai spus.')
    p.keyboard.press('Enter')
    expect(p.locator('#b-opreste')).to_be_visible()
    expect(p.locator('#b-opreste')).to_be_hidden(timeout=180000)
    assert 'QFE' in p.locator('.msg .text').last.inner_text()
    conv = os.listdir(os.path.join(app.data, 'conversatii'))
    assert len(conv) == 1
    assert app.close() and app.children() == []


@pytest.mark.live
def test_closed_while_answering(start):
    app = start()
    p = app.page
    expect(p.locator('#app')).to_be_visible(timeout=90000)
    p.locator('#i-text').fill('Explică pe larg, în 1500 de cuvinte, toate tipurile de ceață.')
    p.keyboard.press('Enter')
    expect(p.locator('.pasi')).to_contain_text(re.compile('Caut|Citesc|Consult|Scriu'), timeout=90000)
    assert app.close()
    time.sleep(2)
    assert app.children() == []
