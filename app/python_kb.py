"""Shipped as python\\python.exe: runs the command AGENTS.md prescribes, `python tools/kb.py ...`, and nothing else.

The target computer needs no Python, the command line stays the one used in the project folder, and the assistant (allowed to
run `python` without asking) cannot run other code.
"""
import os
import runpy
import sys

# Standard-library modules used by tools/*.py; listed so that PyInstaller bundles them.
import argparse, collections, difflib, glob, hashlib, json, math, pickle, re, shutil, tempfile, unicodedata, urllib.parse  # noqa: E401,F401

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(sys.executable))), 'cunostinte')
TOOL = os.path.join(ROOT, 'tools', 'kb.py')


def main(args):
    while args and args[0] in ('-u', '-B', '-X', 'utf8'):
        args = args[1:]
    if args[:1] in (['--version'], ['-V']):
        print('Python ' + sys.version.split()[0])
        return 0
    path = args[0] if args else ''
    if not any(os.path.isfile(p) and os.path.samefile(p, TOOL) for p in (path, os.path.join(ROOT, path))):
        print('Aici se poate rula numai: python tools/kb.py ask|facts|show|toc|term|find|figs ...', file=sys.stderr)
        return 2
    sys.argv = args
    runpy.run_path(TOOL, run_name='__main__')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
