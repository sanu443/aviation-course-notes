"""Stands in for copilot.exe: same arguments, same JSON lines. The question chooses the behaviour."""
import json
import os
import sys
import time

args = sys.argv[1:]
prompt = next(a[9:] for a in args if a.startswith('--prompt='))
sid = args[args.index('--session-id') + 1]
home = os.environ['COPILOT_HOME']
os.makedirs(os.path.join(home, 'session-state', sid), exist_ok=True)
with open(os.path.join(home, 'apeluri.jsonl'), 'a', encoding='utf-8') as f:
    f.write(json.dumps({'args': args, 'cwd': os.getcwd(), 'path': os.environ['PATH'],
                        'env': sorted(k for k in os.environ if 'TOKEN' in k and 'CLAUDE' not in k)}) + '\n')
sys.stdout.reconfigure(encoding='utf-8')


def out(kind, **d):
    print(json.dumps({'type': kind, 'data': d}), flush=True)


def say(text, step=7, pause=0.0):
    for i in range(0, len(text), step):
        out('assistant.message_delta', deltaContent=text[i:i + step])
        time.sleep(pause)
    out('assistant.message', content=text)


def end(code=0):
    print(json.dumps({'type': 'result', 'exitCode': code}), flush=True)
    sys.exit(code)


out('session.start', sessionId=sid)
print('not json', flush=True)
if 'FARACONT' in prompt:
    print('Error: No authentication information found.', file=sys.stderr)
    end(1)
if 'EROARE' in prompt:
    out('session.error', message='Execution failed: Model "x" is not available.')
    end(1)
if 'CADE' in prompt:
    out('assistant.message_delta', deltaContent='încep')
    os._exit(3)
if 'GOL' in prompt:
    end()
out('assistant.message_delta', deltaContent='Caut mai întâi…')
out('assistant.message', content='Caut mai întâi…', toolRequests=[{'name': 'powershell'}])
out('tool.execution_start', toolName='powershell', arguments={'command': 'python tools/kb.py ask "ce e QNH" "altimetru" -c met'})
time.sleep(0.4)
if 'LENT' in prompt:
    say('rând lung de text. ' * 400, 20, 0.05)
elif 'XSS' in prompt:
    say('<img src=x onerror="window.spart=1"><script>window.spart=1</script>\n\n[a](javascript:window.spart=1) '
        '<b onclick="window.spart=1">gras</b> ![x](https://example.com/a.png)')
elif 'FIGURA' in prompt:
    say('Iată figura:\n\n![Busola](AR-NCN-ATO/0f26e70157bd4c45f825795cdcd20fbd_img.jpg)\n\nși `AR-NCCGA-ATO-A Cunoașterea '
        'Generală a Aeronavei - Ed.2 2024/ceacc532e2a10e3ab8d1c08c44c1a524_img.jpg`\n\nsau '
        'AR-NCN-ATO/401fe9e8dac2a2e82e8bd3be55e6d832_img.jpg\n\n![lipsa](kb/ffffffffffffffffffffffffffffffff_img.jpg)\n\n'
        '[Altă figură](<../AR-NCN-ATO/c85b57b2414f341860dfc338e1cf2509_img.jpg>)\n\n*Sursă: nav/p1-04/05*')
elif 'BUSOLA' in prompt:
    say('Pe cap est sau vest busola greșește când accelerați: „Erorile cauzate de accelerații sunt maxime atunci când aeronava se '
        'deplasează pe capurile magnetice est (090) sau vest (270) și zero atunci când se afla pe capurile magnetice nord (360) '
        'sau sud (180).” (nav/p1-04/05)\n\n*Surse: nav/p1-04/05*')
elif 'LUNG' in prompt:
    say('\n\n'.join(f'Paragraful {i} ' + 'cuvânt ' * 30 for i in range(60)) + '\n\n*Sursă: met/10/02*', 400)
elif 'URIAS' in prompt:
    say('x' * 3000 + '\n\n| a | b |\n|---|---|\n' + '| ' + 'foartelung' * 60 + ' | 2 |\n', 500)
else:
    say('**QNH** este presiunea redusă la nivelul mării. Formula $p = \\frac{F}{S}$ și 5$ sau 10$.\n\n- unu\n- doi\n\n'
        f'Ai întrebat: {prompt}\n\n*Sursă: met/10/02, cga/09/05*')
end()
