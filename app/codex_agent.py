"""ChatGPT side. The assistant is OpenAI's Codex CLI (codex.exe), run in the course folder as a user would:

    codex exec --json --skip-git-repo-check -c sandbox_mode="read-only" ...   (the question on stdin)
    codex exec resume <session> ...                                            (next questions of a conversation)

As with Copilot CLI (agent.py), the application adds no system prompt, tools or text: Codex reads the folder's AGENTS.md and
runs `python tools/kb.py` itself, inside its read-only sandbox. The account is in codex_account.py.
"""
import json
import os
import re

from agent import activity, kill, run_cli, with_history
from codex_runtime import LEAN, codex_args, codex_environment, codex_home
from copilot_runtime import CopilotError

OPTIONS = ('--json', '--skip-git-repo-check')
PASSING = re.compile(r'reconnecting|falling back|model metadata', re.I)      # Codex retries by itself after these


def codex_command(exe, session_id=None, model='auto'):
    """The question itself comes on stdin (`-`), so its first character or its length never matter."""
    cmd = codex_args(exe, 'exec', *(['resume'] if session_id else []), *OPTIONS)
    for s in LEAN:
        cmd += ['-c', s]
    if model not in ('', 'auto'):               # auto = Codex's own default for the account (gpt-6.2-sol: it does not route)
        cmd += ['-m', model]
    return cmd + ([session_id] if session_id else []) + ['-']


class CodexTurn:
    """Reads `codex exec --json` lines: emit(dict) receives progress; .answer is the final text. log = the journal."""

    def __init__(self, emit, log=lambda *a, **k: None):
        self.emit, self.log = emit, log
        self.answer, self.error, self.session, self.ended, self.tools, self.usage = '', None, None, False, 0, None
        self.failed = False

    def feed(self, line):
        try:
            ev = json.loads(line)
            kind, item = ev['type'], ev.get('item') or {}
        except (ValueError, KeyError, TypeError):
            return
        what = item.get('type')
        if kind == 'thread.started':
            self.session = ev.get('thread_id')
        elif kind == 'item.started' and what == 'command_execution':
            self.tools += 1
            self.emit({'t': 'pas', 'v': activity('shell', {'command': item.get('command', '')})})
        elif kind == 'item.completed' and what == 'command_execution':
            out, code = item.get('aggregated_output') or '', item.get('exit_code')
            bad = code != 0 or 'Traceback (most recent call last)' in out
            # A failed command is the usual cause of a wrong answer (the course files could not be read): keep its output.
            self.log('comanda', cli='codex', comanda=item.get('command'), cod=code, caractere=len(out),
                     **({'iesire': out[-1200:]} if bad else {}))
        elif kind == 'item.started' and what in ('web_search', 'mcp_tool_call', 'file_change'):
            self.tools += 1
            self.log('comanda', cli='codex', unealta=what)
            self.emit({'t': 'pas', 'v': 'Caut pe internet…' if what == 'web_search' else 'Consult materialele…'})
        elif kind == 'item.completed' and what == 'agent_message':
            text = item.get('text') or ''
            if text:                            # a later message replaces a progress note written before a search
                self.answer = text
                self.emit({'t': 'sterge'})
                self.emit({'t': 'delta', 'v': text})
        elif kind == 'error' or kind == 'item.completed' and what == 'error':
            msg = ev.get('message') or item.get('message') or 'eroare'
            if not PASSING.search(msg):
                self.error = msg
            self.log('cli_eroare', cli='codex', mesaj=msg)
        elif kind == 'turn.failed':
            self.error = (ev.get('error') or {}).get('message') or self.error or 'eroare'
            self.ended = self.failed = True
            self.log('cli_eroare', cli='codex', mesaj=self.error, final=True)
        elif kind == 'turn.completed':
            self.ended, self.usage = True, ev.get('usage')


class CodexAgent:
    """Runs Codex CLI in the course folder, once per question. Same interface as agent.Agent."""

    def __init__(self, folder, data_dir, exe, ambient=False, log=lambda *a, **k: None):
        self.folder, self.exe, self.ambient, self.log = folder, exe, ambient, log
        self.home = codex_home(data_dir, ambient)
        self._procs = set()

    def _run(self, session, prompt, model, emit, stopped):
        cmd = codex_command(self.exe, session, model)
        self.log('cli_pornit', cli='codex', program=cmd[0], argumente=cmd[1:], folder=self.folder, sesiune_cunoscuta=bool(session))
        turn = CodexTurn(emit, self.log)
        os.makedirs(self.home, exist_ok=True)
        text, code, timed_out = run_cli(cmd, self.folder, codex_environment(self.folder, self.home, self.ambient), turn, stopped,
                                        self._procs, text=prompt)
        self.log('cli_oprit', cli='codex', cod=code, comenzi=turn.tools, eveniment_final=turn.ended, eroare_cli=turn.error,
                 consum=turn.usage, stderr=text[-1500:])
        return turn, text, code, timed_out

    def chat(self, conv, question, model, emit, stopped):
        """Run one turn. emit(dict) receives progress; returns the final answer text. Keeps Codex's session id in conv."""
        session = conv.get('sesiune_codex')
        turn, text, code, timed_out = self._run(session, question if session else with_history(conv, question), model, emit, stopped)
        if session and not turn.session and not stopped.is_set() and re.search(r'no rollout found|not found', text, re.I):
            # Codex no longer has that session (its files were cleaned): start a new one with the conversation text.
            conv.pop('sesiune_codex', None)
            turn, text, code, timed_out = self._run(None, with_history(conv, question), model, emit, stopped)
        if turn.session:
            conv['sesiune_codex'] = turn.session
        if stopped.is_set():
            return turn.answer
        if timed_out:
            raise CopilotError('timeout')
        if turn.failed or not turn.answer or not turn.ended:
            raise CopilotError(turn.error or text[-800:] or f'codex.exe s-a oprit ({code})')
        return turn.answer

    def kill_all(self):
        for p in list(self._procs):
            kill(p)
