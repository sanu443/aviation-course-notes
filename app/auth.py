"""Authentication: the user's GitHub account (sign-in, status, sign-out, model list), through the SDK over the same copilot.exe
that answers the questions. No request to a model is made here, so nothing uses Copilot credits.

Where the sign-in lives: the account name in <data>/copilot/config.json, the token in Windows Credential Manager.
"""
import asyncio
import json
import os
import re
import threading

from copilot import CopilotClient, RuntimeConnection
from copilot.rpc import (AuthLoginAdvanceRequest, AuthLoginBeginRequest, AuthLoginCancelRequest, AuthLoginMethod,
                         AuthLoginResultStatus, AuthLoginStepKind, LoginProviderKind)

from copilot_runtime import NO_ACCESS, environment, friendly, kind


def bare(host):
    return re.sub(r'^https?://', '', host or '').rstrip('/').lower()


class Account:
    """login['stare']: nimic | pornire | browser | cod | acord | verificare | gata | eroare."""

    def __init__(self, folder, data_dir, exe, ambient=False, log=lambda msg: None):
        self.log, self.exe = log, exe
        self.home = os.path.join(data_dir, 'copilot')
        self.ambient = ambient          # development only: use this computer's Copilot CLI settings and account
        self.env = environment(folder, self.home, ambient)
        self.client = None
        self.login = {'stare': 'nimic'}
        self._task = self._consent = None
        self.loop = asyncio.new_event_loop()
        threading.Thread(target=self.loop.run_forever, daemon=True).start()
        self._client_lock, self._login_lock = asyncio.Lock(), asyncio.Lock()

    def call(self, coro, timeout=None):
        """Run one of the coroutines below from another thread."""
        return asyncio.run_coroutine_threadsafe(coro, self.loop).result(timeout)

    # ---- the SDK client ------------------------------------------------------------------------------------
    async def _connect(self):
        os.makedirs(self.home, exist_ok=True)
        client = CopilotClient(mode='coding-agent', runtime=RuntimeConnection.for_spawned_stdio(
            path=self.exe if isinstance(self.exe, str) else self.exe[0], env=self.env, working_directory=self.home,
            **({} if self.ambient else {'base_directory': self.home})))
        await client.start()
        return client

    async def _client(self):
        async with self._client_lock:
            if self.client is None:
                self.client = await self._connect()
            return self.client

    async def restart(self):
        async with self._client_lock:
            client, self.client = self.client, None
            if client:
                try:
                    await asyncio.wait_for(client.stop(), 15)
                except Exception:
                    try:
                        await client.force_stop()
                    except Exception:
                        pass

    # ---- status --------------------------------------------------------------------------------------------
    async def status(self):
        try:
            s = await (await self._client()).get_auth_status()
        except Exception as e:          # the helper process died (sleep, antivirus): one fresh start
            self.log(f'Stare cont, se reîncearcă: {type(e).__name__}: {e}')
            await self.restart()
            s = await (await self._client()).get_auth_status()
        return {'conectat': bool(s.is_authenticated), 'cont': s.login, 'gazda': re.sub(r'^https?://', '', s.host or '')}

    async def models(self):
        out = [{'id': m.id, 'nume': getattr(m, 'name', None) or m.id} for m in await (await self._client()).list_models()]
        return [m for m in out if m['id'] != 'auto']

    async def forget_session(self, sid):
        try:
            await (await self._client()).delete_session(sid)
        except Exception:
            pass

    # ---- sign-in -------------------------------------------------------------------------------------------
    async def begin_login(self, host, method, open_url):
        async with self._login_lock:        # a double click must not leave two attempts running
            await self._cancel()
            self.login = {'stare': 'pornire'}
            self._task = asyncio.ensure_future(self._login(host, method, open_url))

    async def cancel_login(self):
        async with self._login_lock:
            await self._cancel()

    async def _cancel(self):
        if self._task and not self._task.done():
            if self.login['stare'] == 'verificare':     # GitHub has already accepted and the account is saved: let it finish
                await asyncio.wait([self._task], timeout=20)
                if self._task.done():
                    return
            self._task.cancel()
            try:
                await self._task
            except (asyncio.CancelledError, Exception):
                pass
        self.login = {'stare': 'nimic'}

    def answer_consent(self, yes):
        consent = self._consent
        if consent:
            self.loop.call_soon_threadsafe(lambda: consent.done() or consent.set_result(yes))

    async def _login(self, host, method, open_url):
        flow = api = session = None
        try:
            client = await self._client()
            session = await client.create_session(tools={'available_tools': []})      # carries the login calls; asks nothing
            api = session.rpc.accounts.login
            ghe = bool(host) and host != 'github.com'
            begun = await api.begin(AuthLoginBeginRequest(
                kind=LoginProviderKind.GIT_HUB_ENTERPRISE_CLOUD if ghe else LoginProviderKind.GIT_HUB,
                method=AuthLoginMethod.DEVICE_CODE if method == 'cod' else AuthLoginMethod.WEB))
            flow = begun.flow_id
            await self._follow(api, flow, begun.step, host, open_url)
            flow = None                     # finished: there is nothing left to cancel
            self.login = {'stare': 'verificare'}
            await self._verify()
        except asyncio.CancelledError:
            await self._abandon(api, flow)
            raise
        except Exception as e:
            self.log(f'Conectare eșuată ({host}, {method}): {type(e).__name__}: {e}')
            await self._abandon(api, flow)
            self.login = {'stare': 'eroare', 'mesaj': self._login_message(e, host), 'detalii': str(e)[:600]}
        finally:
            self._consent = None
            if session is not None and self.client is not None:
                asyncio.ensure_future(self.forget_session(session.session_id))

    async def _follow(self, api, flow, step, host, open_url):
        """Do what each step asks until GitHub says the account is signed in."""
        while True:
            value = None
            if step.kind == AuthLoginStepKind.INPUT_REQUIRED:
                value = host
            elif step.kind == AuthLoginStepKind.OPEN_URL:
                # Let the user choose the account; otherwise GitHub silently takes the one already open in the browser.
                url = step.url + ('&' if '?' in step.url else '?') + 'prompt=select_account'
                self.login = {'stare': 'browser', 'url': url}
                open_url(url)
            elif step.kind == AuthLoginStepKind.DEVICE_CODE:
                self.login = {'stare': 'cod', 'url': step.verification_uri, 'cod': step.user_code}
                open_url(step.verification_uri)
            elif step.kind == AuthLoginStepKind.ERROR:
                raise RuntimeError(step.message or 'login error')
            elif step.kind == AuthLoginStepKind.COMPLETED:
                st = step.result.status if step.result else AuthLoginResultStatus.COMPLETED
                if st == AuthLoginResultStatus.COMPLETED:
                    return
                if st == AuthLoginResultStatus.NEEDS_PLAINTEXT_CONSENT:
                    self.log('Conectare: Windows Credential Manager nu este disponibil')
                    self._consent = self.loop.create_future()
                    self.login = {'stare': 'acord'}
                    value = 'true' if await self._consent else 'false'
                elif st == AuthLoginResultStatus.NEEDS_ACCOUNT_SELECTION and len(step.result.accounts or []) == 1:
                    value = step.result.accounts[0].account_id
                else:                       # declined, or several accounts: never pick one for the user
                    raise RuntimeError('declined')
            step = await api.advance(AuthLoginAdvanceRequest(flow, value), timeout=1000)

    async def _verify(self):
        await self.restart()                # a fresh runtime reads the saved account
        if not (await self.status())['conectat']:
            raise RuntimeError('account not saved after login')
        try:
            await self.models()             # refused here if the account has no Copilot access
        except Exception as e:
            self.log(f'Conectare: lista modelelor: {e}')
            if kind(e) in NO_ACCESS:
                await self.logout()
                self.login = {'stare': 'eroare', 'mesaj': friendly(e), 'detalii': str(e)[:600]}
                return
            # A network hiccup, a rate limit: the account is good, so keep it.
        self.login = {'stare': 'gata'}

    @staticmethod
    async def _abandon(api, flow):
        if flow:
            try:
                await asyncio.wait_for(api.cancel(AuthLoginCancelRequest(flow)), 10)
            except (Exception, asyncio.CancelledError):
                pass

    @staticmethod
    def _login_message(e, host):
        low = str(e).lower()
        if 'expired' in low and 'code' in low:
            return 'Codul a expirat. Încercați din nou.'
        if 'denied' in low or 'declined' in low:
            return 'Conectarea a fost refuzată. Încercați din nou.'
        if 'error sending request' in low and host and host != 'github.com':
            return f'Nu pot contacta adresa „{host}”. Verificați adresa și conexiunea (VPN).'
        if 'not saved' in low:
            return 'Contul nu a putut fi salvat în Windows. Încercați din nou.'
        return friendly(e)

    # ---- sign-out ------------------------------------------------------------------------------------------
    # Copilot CLI keeps its token under the same Credential Manager name (host:login.copilot-cli). If the CLI on this computer
    # uses the same account, signing out here only forgets the account and leaves that token alone.
    @staticmethod
    def _read_config(path):
        with open(path, encoding='utf-8') as f:
            return json.loads(re.sub(r'^\s*//.*$', '', f.read(), flags=re.M))

    def _shared_with_cli(self, host, login):
        try:
            users = self._read_config(os.path.join(os.path.expanduser('~'), '.copilot', 'config.json')).get('loggedInUsers') or []
            return any(bare(u.get('host')) == bare(host) and (u.get('login') or '').lower() == (login or '').lower() for u in users)
        except FileNotFoundError:
            return False
        except (OSError, ValueError, AttributeError):
            return True         # cannot tell: do not delete a token that may belong to the CLI

    def _forget_account(self, host, login):
        path = os.path.join(self.home, 'config.json')
        cfg = self._read_config(path)

        def same(u):
            return bare(u.get('host')) == bare(host) and (u.get('login') or '').lower() == (login or '').lower()
        others = [u for u in cfg.get('loggedInUsers') or [] if not same(u)]
        for key in ('loggedInUsers', 'lastLoggedInUser'):
            cfg.pop(key, None)
        if others:
            cfg['loggedInUsers'], cfg['lastLoggedInUser'] = others, others[-1]
        with open(path + '.tmp', 'w', encoding='utf-8') as f:
            json.dump(cfg, f, indent=2)
        os.replace(path + '.tmp', path)

    async def logout(self):
        """Sign out of every account saved by this app; raises if one is still signed in."""
        if not self.ambient:
            for _ in range(5):
                client = await self._client()
                s = await client.get_auth_status()
                if not s.is_authenticated:
                    break
                try:
                    if self._shared_with_cli(s.host, s.login):
                        await self.restart()        # not running while its file changes
                        self._forget_account(s.host, s.login)
                    else:
                        await client.rpc.account.logout_current()
                        await self.restart()
                except Exception as e:
                    self.log(f'Deconectare: {type(e).__name__}: {e}')
                    await self.restart()
                    raise
            else:
                raise RuntimeError('still signed in')
        self.login = {'stare': 'nimic'}
        await self.restart()
