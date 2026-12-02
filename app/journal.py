"""The diagnostic journal: one JSON object per line in <data>/jurnal/jurnal.jsonl, written for an agent to read, not for a person.

Every important step leaves one event (start, course-folder check, sign-in, each question, each command the assistant ran in
the course folder, the answer or the error with its cause). `export` puts the current state and the last events in one text
file that the user sends back. Events and how to read them: docs/backend/journal.md.

Crashes (`start_run`): uncaught exceptions of any thread become `exceptie_neprinsa`; a hard crash of Python itself is written
by `faulthandler` to cadere-python.txt; rulare.json exists while the program runs, so the next start knows the last one did
not end normally (`inchidere_neasteptata`). The launcher reads the same folder when the program cannot start at all.
"""
import faulthandler
import json
import os
import re
import sys
import threading
import time
import traceback
import uuid

LIMIT = 1_000_000          # bytes before the file is rotated to jurnal.jsonl.vechi
EXPORT_BYTES = 400_000     # at most this much of the newest events in a report
SECRETS = [
    (re.compile(r'eyJ[\w-]{10,}\.[\w-]{10,}\.[\w-]{5,}'), '<jwt>'),
    (re.compile(r'\b(gh[opusr]_|github_pat_|sk-|rt_|oaiapp_)[\w-]{12,}'), r'\1<secret>'),
    (re.compile(r'(?i)(bearer|token|authorization:)\s+[\w.~+/=-]{16,}'), r'\1 <secret>'),
    (re.compile(r'(?i)\b(code|state|code_challenge|code_verifier|access_token|refresh_token|id_token|nonce)=[^&\s"\']+'), r'\1=<secret>'),
]


def clean(value, limit=2000):
    """JSON-able copy without secrets and without huge strings."""
    if isinstance(value, str):
        for pattern, to in SECRETS:
            value = pattern.sub(to, value)
        return value if len(value) <= limit else f'{value[:limit]}…(+{len(value) - limit})'
    if isinstance(value, dict):
        return {str(k): clean(v, limit) for k, v in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [clean(v, limit) for v in list(value)[:60]]
    if isinstance(value, (int, float, bool)) or value is None:
        return value
    return clean(str(value), limit)


class Journal:
    """journal(ev, **fields) writes one event; journal('free text') writes a note (old log(msg) callers)."""

    def __init__(self, data_dir):
        self.folder = os.path.join(data_dir, 'jurnal')
        os.makedirs(self.folder, exist_ok=True)
        self.path = os.path.join(self.folder, 'jurnal.jsonl')
        for old in ('jurnal.jsonl', 'jurnal.jsonl.vechi'):      # before 2026-12: the journal was in the data folder itself
            try:
                if os.path.exists(os.path.join(data_dir, old)) and not os.path.exists(os.path.join(self.folder, old)):
                    os.replace(os.path.join(data_dir, old), os.path.join(self.folder, old))
            except OSError:
                pass
        self.crash_path = os.path.join(self.folder, 'cadere-python.txt')
        self.marker = os.path.join(self.folder, 'rulare.json')
        self.run = uuid.uuid4().hex[:8]         # one id per start of the program: separates the runs in the file
        self.previous = None                    # set by start_run: the last run did not end normally
        self._lock = threading.Lock()
        self._n = 0
        self._crash_file = None

    # ---- crashes -----------------------------------------------------------------------------------------------
    def start_run(self, **info):
        """Called once at program start. Reports what the last run left behind, then arms the crash capture."""
        last = None
        try:
            with open(self.marker, encoding='utf-8') as f:
                last = json.load(f)
        except (OSError, ValueError):
            last = {} if os.path.exists(self.marker) else None
        native = ''
        try:
            with open(self.crash_path, encoding='utf-8', errors='replace') as f:
                native = f.read().strip()
            if native:
                os.replace(self.crash_path, self.crash_path.replace('.txt', '.vechi.txt'))
        except OSError:
            pass
        if last is not None:
            self.previous = {'run': (last or {}).get('run'), 'pornit': (last or {}).get('t'), 'cadere_python': native[-3000:]}
            self('inchidere_neasteptata', **self.previous)
        elif native:
            self('cadere_nativa', text=native[-3000:])
        try:
            with open(self.marker, 'w', encoding='utf-8') as f:
                json.dump({'run': self.run, 't': time.strftime('%Y-%m-%dT%H:%M:%S'), 'pid': os.getpid(), **info}, f)
        except OSError:
            pass
        try:            # native crash of Python (access violation, stack overflow): a traceback of every thread
            self._crash_file = open(self.crash_path, 'w', encoding='utf-8')
            faulthandler.enable(self._crash_file, all_threads=True)
        except (OSError, RuntimeError, ValueError):
            pass
        sys.excepthook = lambda t, v, tb: self('exceptie_neprinsa', fir='principal', eroare=f'{t.__name__}: {v}',
                                               traceback=''.join(traceback.format_exception(t, v, tb)))
        threading.excepthook = lambda a: self('exceptie_neprinsa', fir=getattr(a.thread, 'name', '?'),
                                              eroare=f'{a.exc_type.__name__}: {a.exc_value}',
                                              traceback=''.join(traceback.format_exception(a.exc_type, a.exc_value, a.exc_traceback)))

    def end_run(self):
        """A normal end: the next start will not report a crash."""
        try:
            faulthandler.disable()
            if self._crash_file:
                self._crash_file.close()
            if os.path.exists(self.crash_path) and not os.path.getsize(self.crash_path):
                os.remove(self.crash_path)
            os.remove(self.marker)
        except OSError:
            pass

    def __call__(self, ev, **fields):
        if not fields and (' ' in ev or '\n' in ev):
            ev, fields = 'nota', {'text': ev}
        with self._lock:
            self._n += 1
            line = json.dumps({'t': time.strftime('%Y-%m-%dT%H:%M:%S'), 'run': self.run, 'n': self._n, 'ev': ev, **clean(fields)},
                              ensure_ascii=False)
            try:
                if os.path.exists(self.path) and os.path.getsize(self.path) > LIMIT:
                    os.replace(self.path, self.path + '.vechi')
                with open(self.path, 'a', encoding='utf-8', newline='\n') as f:
                    f.write(line + '\n')
            except OSError:
                pass

    def tail(self, size=EXPORT_BYTES):
        """The newest events, whole lines, oldest first; continues into the rotated file when the current one is short."""
        out = ''
        for path in (self.path, self.path + '.vechi'):
            try:
                with open(path, 'rb') as f:
                    f.seek(0, 2)
                    start = max(0, f.tell() - (size - len(out)))
                    f.seek(start)
                    raw = f.read().decode('utf-8', 'replace').replace('\r\n', '\n')
            except OSError:
                continue
            if start:
                raw = raw.split('\n', 1)[-1]
            out = raw + out
            if len(out) >= size:
                break
        return out

    def export(self, state):
        """The text of a report: a header for the reader, the state now, then the events."""
        self('export')
        head = ('# Asistent Aeroclubul României: raport de diagnostic. Trimiteți acest fișier celui care v-a dat aplicația.\n'
                '# For the developer or a coding agent: JSON lines; "stare_acum" is the state at export, the rest are events,\n'
                '# oldest first, "run" = one start of the program. Start from the last "eroare"/"raspuns" and read back to its\n'
                '# "intrebare". Events are explained in docs/backend/journal.md of the project.\n')
        extra = ''
        for name in ('cadere-python.vechi.txt', 'lansator.txt'):        # left by an earlier crash, or by the launcher
            try:
                with open(os.path.join(self.folder, name), encoding='utf-8', errors='replace') as f:
                    text = f.read()[-6000:].strip()
                if text:
                    extra += json.dumps({'ev': 'fisier', 'nume': name, 'text': clean(text, 6000)}, ensure_ascii=False) + '\n'
            except OSError:
                pass
        return head + json.dumps({'ev': 'stare_acum', 't': time.strftime('%Y-%m-%dT%H:%M:%S'), 'run': self.run, **clean(state, 4000)},
                                 ensure_ascii=False) + '\n' + extra + self.tail()
