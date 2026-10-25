#!/usr/bin/env python3
# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-C (records, consistency, conventions and hygiene) (lane 'c').
# Its own probe, copied from the lane's tmpfs scratch path 'run_home_path_checker.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed, 0 unused import(s), 0 unread global(s) renamed.
"""Run the freeze's own util/home_path_literal_check.py in FILE mode (no git) over the changed files in
G-PATH scope, rooted at ./changed with the freeze's baseline; print the exit code, the number of FAIL lines
and the checker's summary line(s) only."""
import os
import subprocess
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()

def _p16_write(data, *args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.write(data)


D = os.path.dirname(os.path.abspath(__file__))
files = []
for line in _p16_lines(os.path.join(D, "freeze_namestatus.txt")):
    st, p = line.rstrip("\n").split("\t", 1)
    if p.split("/")[0] in ("util", "scripts", ".github") and p.endswith((".bash", ".sh", ".py", ".yml")):
        files.append(os.path.join(D, "changed", p))
cmd = [sys.executable, "-I", os.path.join(D, "home_path_literal_check.py"), "--root", os.path.join(D, "changed"),
       "--baseline", os.path.join(D, "home_path_literal_baseline.json"), *files]
r = subprocess.run(cmd, capture_output=True, text=True, env=dict(os.environ, TMPDIR=D))
out = r.stdout.splitlines()
_p16_write(r.stdout + "\n--stderr--\n" + r.stderr, os.path.join(D, "home_path_checker.out"), "w")
print("files passed:", len(files))
print("exit:", r.returncode)
print("FAIL lines:", sum(1 for l in out if l.startswith("FAIL")))
for l in out:
    if not l.startswith(("FAIL", "util/", "  ", "NOTE")) and l.strip():
        print("  |", l[:200])
if r.stderr.strip():
    print("stderr:", r.stderr.strip()[:300])
