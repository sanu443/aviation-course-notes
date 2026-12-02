"""Shared by the ChatGPT sign-in (codex_account.py) and questions (codex_agent.py): how codex.exe is started.

Codex CLI is OpenAI's own agent; with a ChatGPT plan it is the supported way to run an agent in a folder. Like Copilot CLI it
reads the folder's AGENTS.md by itself. The settings below only say where it keeps its data and what it may do on the computer.
"""
import os

# Read-only: the assistant may run commands that read the course folder (the search), never write. On Windows this needs
# Codex's sandbox; "unelevated" is the variant that asks for no administrator rights. Without a sandbox Codex refuses every
# command ("blocked by policy"). allow_login_shell=false: PowerShell profiles of the computer are not run.
# forced_login_method: only a ChatGPT sign-in is accepted, never an API key (documented in OpenAI's Codex authentication page).
# cli_auth_credentials_store="file": the tokens are always in <CODEX_HOME>\auth.json, which CodexAccount._status reads; the
# default "auto" could put them in the Windows credential store, where the app would not see them.
SETTINGS = ('sandbox_mode="read-only"', 'approval_policy="never"', 'windows.sandbox="unelevated"', 'allow_login_shell=false',
            'forced_login_method="chatgpt"', 'cli_auth_credentials_store="file"')
# Codex features a course question never uses. Each one adds text or tools that are sent again on every step of every question
# (an `ask` costs one more step), so they are switched off: −11 % of Luna's fixed prompt, measured with `codex debug prompt-input`.
# Web search off: answers come only from the courses (cunostinte/AGENTS.md), and Sol searched the web in a test instead.
# Nothing is added: the model still sees only Codex's own prompt and the folder's AGENTS.md.
LEAN = ('features.sleep_tool=false', 'features.apps=false', 'features.plugins=false', 'features.image_generation=false',
        'skills.bundled.enabled=false', 'web_search="disabled"')
DROP = ('OPENAI_API_KEY', 'OPENAI_BASE_URL', 'CODEX_HOME', 'CODEX_API_KEY', 'CODEX_ACCESS_TOKEN')


def codex_home(data_dir, ambient=False):
    """ambient (development, --cont-local): the Codex installed on this computer, with its account."""
    return os.environ.get('CODEX_HOME') or os.path.join(os.path.expanduser('~'), '.codex') if ambient else os.path.join(data_dir, 'codex')


def codex_environment(folder, home, ambient=False):
    """folder = course folder, home = Codex's data folder. Sign-in and questions must see the same account."""
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith('_PYI')}
    if not ambient:
        for k in [k for k in env if k.upper() in ('PATH', 'PYTHONPATH', 'PYTHONHOME') + DROP]:
            del env[k]
        root = os.environ.get('SystemRoot', r'C:\Windows')
        env['PATH'] = os.pathsep.join([os.path.join(os.path.dirname(folder), 'python'), os.path.join(root, 'System32'),
                                       root, os.path.join(root, 'System32', 'WindowsPowerShell', 'v1.0')])
    env['CODEX_HOME'] = home
    return env


def codex_args(exe, *command):
    """exe (path, or a list in tests) + a subcommand + the settings every start needs."""
    cmd = (list(exe) if isinstance(exe, (list, tuple)) else [exe]) + list(command)
    for s in SETTINGS:
        cmd += ['-c', s]
    return cmd
