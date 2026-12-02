"""Shared by sign-in (auth.py) and questions (agent.py): the environment copilot.exe runs in, and its errors in Romanian."""
import os
import re
import subprocess

TOKEN_VARS = {'GH_TOKEN', 'GITHUB_TOKEN', 'COPILOT_GITHUB_TOKEN', 'GH_HOST', 'COPILOT_GH_HOST', 'GH_ENTERPRISE_TOKEN',
              'GITHUB_ENTERPRISE_TOKEN'}
NO_WINDOW = getattr(subprocess, 'CREATE_NO_WINDOW', 0)


class CopilotError(Exception):
    pass


def environment(folder, home, ambient=False):
    """folder = course folder, home = Copilot's data folder of this app. Sign-in and questions must see the same account."""
    env = {k: v for k, v in os.environ.items()
           if not k.upper().startswith('_PYI') and (ambient or k.upper() not in TOKEN_VARS)}
    if not ambient:
        # Nothing installed on this computer counts: Windows itself, the bundled `python`, the account chosen in the app.
        for k in [k for k in env if k.upper() in ('PATH', 'PYTHONPATH', 'PYTHONHOME') or k.upper().startswith('COPILOT_')]:
            del env[k]
        root = os.environ.get('SystemRoot', r'C:\Windows')
        env['PATH'] = os.pathsep.join([os.path.join(os.path.dirname(folder), 'python'), os.path.join(root, 'System32'),
                                       root, os.path.join(root, 'System32', 'WindowsPowerShell', 'v1.0')])
        env['GH_CONFIG_DIR'] = os.path.join(home, 'fara-gh')
        env['COPILOT_HOME'] = home
    env['COPILOT_AUTO_UPDATE'] = 'false'
    env['COPILOT_DISABLE_RESUME_AUTO_CD'] = '1'     # an updated program lives in another folder
    return env


MESSAGES = {
    'model': 'Modelul ales nu este disponibil pentru contul dvs. Alegeți alt model din meniul contului.',
    'expirat': 'Conectarea la GitHub a expirat. Deconectați-vă din meniul contului și conectați-vă din nou.',
    'politica': ('Compania nu permite încă folosirea GitHub Copilot în această aplicație. Administratorul GitHub trebuie să '
                 'activeze pentru contul dvs. politica „Copilot CLI”.'),
    'cota': 'Cota lunară de GitHub Copilot a contului s-a epuizat. Alegeți alt model din meniul contului sau încercați luna viitoare.',
    'ritm': 'Prea multe cereri într-un timp scurt. Așteptați un minut și încercați din nou.',
    'licenta': ('Contul nu are acces la GitHub Copilot. Pentru un cont personal, activați Copilot (există și varianta gratuită) la '
                'github.com/settings/copilot; pentru un cont de companie, cereți administratorului GitHub o licență.'),
    'retea': 'Nu mă pot conecta la GitHub. Verificați internetul (sau VPN-ul companiei) și încercați din nou.',
    'alta': 'A apărut o eroare la GitHub Copilot. Încercați din nou.'}
CHATGPT_MESSAGES = {
    'expirat': 'Conectarea la ChatGPT a expirat. Deconectați-vă din meniul contului și conectați-vă din nou.',
    'plan': ('Contul ChatGPT nu are un plan care include Codex (asistentul folosit de aplicație). Verificați planul la '
             'chatgpt.com/settings sau alegeți alt abonament din meniul contului.'),
    'cota': ('S-a atins limita de consum a planului ChatGPT. Încercați mai târziu, verificați la chatgpt.com/settings/usage sau '
             'alegeți alt abonament din meniul contului.'),
    'sandbox': ('Windows nu a permis asistentului să citească folderul cursurilor (protecția Codex nu a pornit). Reporniți '
                'aplicația; dacă se repetă, trimiteți jurnalul din meniul contului.'),
    'model': MESSAGES['model'], 'ritm': MESSAGES['ritm'],
    'capabilitate': 'ChatGPT a refuzat cererea: modelul ales nu acceptă ceva din ea. Alegeți alt model din meniul contului.',
    'retea': 'Nu mă pot conecta la ChatGPT. Verificați internetul (sau VPN-ul companiei) și încercați din nou.',
    'alta': 'A apărut o eroare la ChatGPT. Încercați din nou.'}
NO_ACCESS = ('expirat', 'politica', 'licenta')       # the account itself cannot use Copilot; anything else may pass


def kind(err):
    low = str(err).lower()
    status = getattr(err, 'status_code', None)
    if 'model' in low and 'not available' in low:
        return 'model'
    if re.search(r'not authenticated|no authentication|unauthorized|session_expired|bad credentials|token (has )?expired|'
                 r'invalid token|\b401\b', low) or status == 401:
        return 'expirat'
    if 'policy' in low or re.search(r'(?<![\\/])\badministrator\b', low) or 'not enabled' in low or 'disabled' in low:
        return 'politica'
    if 'quota' in low or 'premium request' in low or status == 402:
        return 'cota'
    if re.search(r'rate.?limit', low) or status == 429:
        return 'ritm'
    if 'license' in low or 'subscription' in low or 'not authorized' in low or 'no access' in low or status == 403 or \
            re.search(r'\b403\b', low):
        return 'licenta'
    if any(w in low for w in ('error sending request', 'dns', 'connect', 'network', 'timed out', 'timeout', 'offline')):
        return 'retea'
    return 'alta'


def chatgpt_kind(err):
    """Texts of Codex CLI and of OpenAI's API behind it."""
    low = str(err).lower()
    if re.search(r'usage.?limit|insufficient_quota|quota', low):
        return 'cota'
    if 'blocked by policy' in low or 'sandbox' in low:
        return 'sandbox'
    if 'not_eligible' in low or 'not supported when using codex with a chatgpt account' in low and 'model' not in low or 'plan' in low and 'upgrade' in low:
        return 'plan'
    if 'unsupported_capability' in low:
        return 'capabilitate'
    if 'model' in low and re.search(r'not.(available|found|supported)|does not exist', low):
        return 'model'
    if re.search(r'not authenticated|not logged in|invalid_user|token.{0,20}(expired|invalid|revoked)|sign in again|\b401\b', low):
        return 'expirat'
    if re.search(r'\b429\b|rate.?limit', low):
        return 'ritm'
    if re.search(r'\b403\b', low):
        return 'plan'
    if re.search(r'urlopen|dns|getaddrinfo|connect|network|timed out|timeout|error sending request', low):
        return 'retea'
    return 'alta'


def friendly(err, provider='github'):
    """Romanian explanation for an error; the technical text is kept apart."""
    return CHATGPT_MESSAGES[chatgpt_kind(err)] if provider == 'chatgpt' else MESSAGES[kind(err)]
