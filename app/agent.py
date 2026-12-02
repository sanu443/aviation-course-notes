"""GitHub Copilot side. The assistant is the compiled Copilot CLI (copilot.exe), run in the course folder exactly as a user would:

    copilot -p "întrebarea" --session-id <conversație> --allow-tool shell(python:*) --output-format json ...

The application adds no system prompt, tools or text: instructions come from the folder's AGENTS.md, the search is
`python tools/kb.py`. The account is in auth.py; both run copilot.exe in the same environment (copilot_runtime.py).
With a ChatGPT plan the same question goes to Codex CLI instead (codex_agent.py), which uses the helpers below.
"""
import json
import os
import re
import subprocess
import threading
import time

from copilot_runtime import NO_WINDOW, CopilotError, environment

TIME_LIMIT = 600


def cli_command(exe, question, session_id, model='auto'):
    """The whole difference from typing in a terminal: --output-format json (to show progress) and the pre-approved search."""
    cmd = list(exe) if isinstance(exe, (list, tuple)) else [exe]
    cmd += [f'--prompt={question}', '--session-id', session_id, '--allow-tool', 'shell(python:*)',
            '--output-format', 'json', '--stream', 'on', '--no-color', '--no-auto-update']
    return cmd if model in ('', 'auto') else cmd + ['--model', model]      # auto = the CLI's own choice


def activity(name, args):
    """What the user sees while a tool runs."""
    a = args if isinstance(args, dict) else {}
    cmd = str(a.get('command', ''))
    m = re.search(r'''kb\.py["']?\s+(\w+)(?:\s+(?:"([^"]*)"|'([^']*)'|([^\s;|]+)))?''', cmd)
    if m:
        q = (m[2] or m[3] or m[4] or '').replace('\\', '').strip('\'"')[:90]     # Codex wraps the whole command in quotes
        return {'ask': f'Caut în cursuri: „{q}”', 'find': f'Caut în cursuri: „{q}”', 'facts': f'Citesc ideile principale din {q}',
                'show': f'Citesc pagina {q}', 'toc': f'Răsfoiesc cuprinsul {q}'.strip(), 'term': f'Caut definiția: „{q}”',
                'figs': f'Caut imagini: „{q}”'}.get(m[1], 'Caut în cursuri…')
    if name == 'view':
        return 'Citesc ' + os.path.basename(str(a.get('path', '')).rstrip('\\/'))[:60]
    if name in ('rg', 'grep', 'glob', 'search'):
        return 'Caut în fișiere…'
    return 'Consult materialele…'


def with_history(conv, question):
    """The CLI does not have this conversation (cleaned up, or the other subscription answered before): give it the text back."""
    if len(conv['mesaje']) < 2:
        return question
    old = [f"{'Utilizator' if m['rol'] == 'user' else 'Asistent'}: {m['text'][:1500]}" for m in conv['mesaje'][-7:-1]]
    return '<conversatia_anterioara>\n' + '\n\n'.join(old) + '\n</conversatia_anterioara>\n\nÎntrebarea de acum: ' + question


def kill(proc):
    if proc.poll() is None:         # the whole tree: a search may be running
        subprocess.run(['taskkill', '/T', '/F', '/PID', str(proc.pid)], capture_output=True, creationflags=NO_WINDOW)
        try:
            proc.wait(5)
        except subprocess.TimeoutExpired:
            proc.kill()


def run_cli(cmd, cwd, env, turn, stopped, procs, text=None):
    """Start a CLI and give its output lines to turn.feed until turn.ended. Returns (stderr text, exit code, timed out).
    text = the prompt, for a CLI that reads it from stdin."""
    proc = subprocess.Popen(cmd, cwd=cwd, env=env, stdin=subprocess.DEVNULL if text is None else subprocess.PIPE,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=NO_WINDOW)
    procs.add(proc)
    err, timed_out = [], threading.Event()
    err_reader = threading.Thread(target=lambda: err.append(proc.stderr.read()), daemon=True)

    def watch():
        end = time.monotonic() + TIME_LIMIT
        while proc.poll() is None:
            if time.monotonic() > end:
                timed_out.set()
            if stopped.wait(0.2) or timed_out.is_set():
                return kill(proc)
    err_reader.start()
    threading.Thread(target=watch, daemon=True).start()
    try:
        if text is not None:
            try:
                proc.stdin.write(text.encode('utf-8'))
                proc.stdin.close()
            except OSError:
                pass
        for line in proc.stdout:
            turn.feed(line.decode('utf-8', 'replace'))
            if stopped.is_set() or turn.ended:
                break
    finally:
        if turn.ended and not stopped.is_set():
            try:
                proc.wait(10)       # let the CLI save the session
            except subprocess.TimeoutExpired:
                pass
        kill(proc)
        procs.discard(proc)
        err_reader.join(5)
    return b''.join(err).decode('utf-8', 'replace').strip(), proc.returncode, timed_out.is_set()


class Turn:
    """Reads the CLI's JSON lines: emit(dict) receives progress; .answer is the final text. log = the journal."""

    def __init__(self, emit, log=lambda *a, **k: None):
        self.emit, self.seg, self.final, self.error, self.exit, self.ended = emit, '', '', None, None, False
        self.log, self.tools = log, 0

    def feed(self, line):
        try:
            ev = json.loads(line)
            kind, d = ev['type'], ev.get('data') or {}
        except (ValueError, KeyError, TypeError):
            return
        if ev.get('agentId') or d.get('parentToolCallId'):      # a helper agent's own messages
            return
        if kind == 'assistant.message_delta':
            self.seg += d.get('deltaContent', '')
            self.emit({'t': 'delta', 'v': d.get('deltaContent', '')})
        elif kind == 'assistant.message':
            text = d.get('content') or ''
            if d.get('toolRequests'):           # text before a search is not the answer
                self.seg = self.final = ''
                self.emit({'t': 'sterge'})
            elif text:
                if self.final or self.seg != text:
                    self.emit({'t': 'sterge'})
                    self.emit({'t': 'delta', 'v': text})
                self.final, self.seg = text, ''
        elif kind == 'tool.execution_start':
            self.tools += 1
            self.log('comanda', cli='copilot', unealta=d.get('toolName'), argumente=d.get('arguments'))
            self.emit({'t': 'pas', 'v': activity(d.get('toolName'), d.get('arguments'))})
        elif kind == 'tool.execution_complete' and d.get('success') is False:
            self.log('comanda_esuata', cli='copilot', rezultat=d.get('error') or d.get('result'))
        elif kind == 'session.error':
            self.error = d.get('message') or 'eroare'
            self.log('cli_eroare', cli='copilot', mesaj=self.error)
        elif kind == 'result':
            self.ended, self.exit = True, ev.get('exitCode')

    @property
    def answer(self):
        return self.final or self.seg


class Agent:
    """Runs Copilot CLI in the course folder, once per question."""

    def __init__(self, folder, data_dir, exe, ambient=False, log=lambda *a, **k: None):
        self.folder = folder            # the course folder: working directory of the CLI
        self.home = os.path.join(data_dir, 'copilot')
        self.ambient, self.exe, self.log = ambient, exe, log
        self._procs = set()

    def known(self, sid):
        return self.ambient or os.path.isdir(os.path.join(self.home, 'session-state', sid))

    def chat(self, conv, question, model, emit, stopped):
        """Run one turn. emit(dict) receives progress; returns the final answer text."""
        sid = conv['sesiune']
        known = self.known(sid)
        prompt = question if known else with_history(conv, question)
        os.makedirs(self.home, exist_ok=True)
        cmd = cli_command(self.exe, prompt, sid, model)
        self.log('cli_pornit', cli='copilot', program=cmd[0], argumente=[a for a in cmd[1:] if not a.startswith('--prompt=')], folder=self.folder,
                 sesiune_cunoscuta=known, cu_istoric=prompt != question)
        turn = Turn(emit, self.log)
        text, code, timed_out = run_cli(cmd, self.folder, environment(self.folder, self.home, self.ambient), turn, stopped,
                                        self._procs)
        self.log('cli_oprit', cli='copilot', cod=code, comenzi=turn.tools, eveniment_final=turn.ended, eroare_cli=turn.error,
                 stderr=text[-1500:])
        if stopped.is_set():
            return turn.answer
        if timed_out:
            raise CopilotError('timeout')
        if not turn.answer or turn.error and not turn.final or not turn.ended:
            raise CopilotError(turn.error or text or f'copilot.exe s-a oprit ({code})')
        return turn.answer

    def kill_all(self):
        for p in list(self._procs):
            kill(p)
