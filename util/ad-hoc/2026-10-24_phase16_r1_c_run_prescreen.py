#!/usr/bin/env python3
# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-C (records, consistency, conventions and hygiene) (lane 'c').
# Its own probe, copied from the lane's tmpfs scratch path 'run_prescreen.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed, 0 unused import(s), 0 unread global(s) renamed.
"""Run the CodeQL prescreen over a list of files (one per line), plus a synthetic canary to prove the
screen reports what it should. Usage: run_prescreen.py <list.txt>"""
import os
import subprocess
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


D = os.path.dirname(os.path.abspath(__file__))
screen = os.path.join(D, "2026-10-05_codeql_python_prescreen.py")
files = [l.strip() for l in _p16_lines(sys.argv[1]) if l.strip()]
env = dict(os.environ, TMPDIR=D)
r = subprocess.run([sys.executable, "-I", screen, *files], cwd=D, capture_output=True, text=True, env=env)
print("files screened:", len(files))
print("exit:", r.returncode)
out = r.stdout.strip().splitlines()
print("output lines:", len(out))
for l in out[:40]:
    print("  ", l)
if r.stderr.strip():
    print("stderr:", r.stderr.strip()[:500])
# canary
cdir = os.path.join(D, "prescreen_canary")
os.makedirs(cdir, exist_ok=True)
cpath = os.path.join(cdir, "canary_probe.py")
with open(cpath, "w") as fh:
    fh.write("import os\nimport json\n\n\ndef f():\n    x = 1\n    data = open('a.txt').read()\n    return data\n")
r2 = subprocess.run([sys.executable, "-I", screen, cpath], cwd=D, capture_output=True, text=True, env=env)
print("canary exit:", r2.returncode)
for l in r2.stdout.strip().splitlines():
    print("   canary:", l)
os.remove(cpath)
