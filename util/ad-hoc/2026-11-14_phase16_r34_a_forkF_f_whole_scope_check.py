#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF/f_whole_scope_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Fork F (Lane 16P-R34A): run a COPY of a baseline checker (G5's util/home_path_literal_check.py or G-TMP's
util/tmp_path_literal_check.py) in its whole-scope CHECK mode on an extracted, non-git scratch tree, with
lsfiles_stub.py standing in for `git ls-files` (the checker reads its git program from `GIT`). Check mode writes
nothing. Prints the summary line, the count of FAIL and NOTE lines, and the exit status.

usage: f_whole_scope_check.py <checker copy> <extracted tree root> <ls-tree -r listing> <out file> [<baseline>]
"""
import os
import subprocess  # nosec B404 - runs the checker copy with a fixed argv
import sys
from pathlib import Path


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


checker, root, listing, out = sys.argv[1:5]
here = Path(__file__).resolve().parent
paths = []
for raw in _p16_lines(listing, "rb"):
    meta, path = raw.rstrip(b"\n").split(b"\t", 1)
    if meta.split()[1] == b"blob":
        paths.append(path)
nul = here / (Path(out).name + ".lsfiles.nul")
nul.write_bytes(b"\0".join(paths) + b"\0")
env = dict(os.environ, GIT=str(here / "lsfiles_stub.py"), F_LSFILES_LIST=str(nul))
argv = [sys.executable, "-B", checker, "--root", root]
if len(sys.argv) > 5:
    argv += ["--baseline", sys.argv[5]]
proc = subprocess.run(argv, capture_output=True, text=True, check=False, env=env)  # nosec B603
Path(out).write_text(proc.stdout + ("\nSTDERR:\n" + proc.stderr if proc.stderr.strip() else ""), encoding="utf-8")
lines = proc.stdout.splitlines()
print(f"exit {proc.returncode}; FAIL lines {sum(ln.startswith('FAIL') for ln in lines)}; NOTE lines {sum(ln.startswith('NOTE') for ln in lines)}")
for ln in lines:
    if ln.startswith("summary"):
        print(ln)
if proc.stderr.strip():
    print("stderr:", proc.stderr.strip()[:300])
