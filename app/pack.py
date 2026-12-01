"""Adds the course folder and Copilot CLI to the built application and zips it. Called by build.ps1."""
import hashlib
import json
import os
import shutil
import sys
import zipfile

repo, out, copilot_exe, work = sys.argv[1:5]
host = sys.argv[5] if len(sys.argv) > 5 else ''


def course_files(repo):
    """Everything in the course folder (cunostinte), except git and personal agent settings."""
    for base, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in ('.git', '__pycache__', '.claude')]
        for f in files:
            if f != '.gitignore':
                yield os.path.relpath(os.path.join(base, f), repo)


dst = os.path.join(out, 'cunostinte')
n = 0
for rel in course_files(repo):
    target = os.path.join(dst, rel)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    shutil.copy(os.path.join(repo, rel), target)
    n += 1
with open(os.path.join(out, 'config.json'), 'w', encoding='utf-8') as h:
    json.dump({'gazda': host}, h)
os.makedirs(os.path.join(out, 'copilot'))
shutil.copy(copilot_exe, os.path.join(out, 'copilot', 'copilot.exe'))

files = sorted(os.path.join(b, f) for b, _, fs in os.walk(out) for f in fs)
digest = hashlib.sha256()
with zipfile.ZipFile(os.path.join(work, 'payload.zip'), 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for path in files:
        rel = os.path.relpath(path, out).replace(os.sep, '/')
        if len(rel) > 170:          # the program folder adds about 70 characters; Windows allows 259
            raise SystemExit(f'Path too long: {rel}')
        with open(path, 'rb') as h:
            data = h.read()
        digest.update(rel.encode() + b'\0' + data)
        stored = rel.endswith(('.jpg', '.png'))
        z.writestr(zipfile.ZipInfo(rel, (2026, 1, 1, 0, 0, 0)), data, zipfile.ZIP_STORED if stored else zipfile.ZIP_DEFLATED, 9)
with open(os.path.join(work, 'version.txt'), 'w') as h:
    h.write('2.0-' + digest.hexdigest()[:10])
print(f'{len(files)} files, {n} in the course folder')
