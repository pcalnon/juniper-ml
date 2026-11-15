#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF/f_baseline_dryrun.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Fork F (Lane 16P-R34A): run a COPY of main's G-TMP checker with `--update-baseline --dry-run` on an extracted,
non-git scratch tree, against a COPY of main's baseline, and class the entries it would change.

The checker's only use of git is `ls-files -z -- <scope dirs>`, taken from the `GIT` environment variable; this
driver points it at lsfiles_stub.py, which prints the tree's tracked paths as `git ls-tree -r <tree>` listed them.
`--dry-run` writes nothing; the baseline copy and the tree are only read. Nothing here runs in the worktree.

usage: f_baseline_dryrun.py <extracted tree root> <ls-tree -r listing of that tree> <checker copy> <baseline copy>
                            <branch path list> <out file for the dry run's full output>
"""
import json
import os
import re
import subprocess  # nosec B404 - runs the checker copy with a fixed argv
import sys
from pathlib import Path


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


root, listing, checker, baseline, branch_list, out = sys.argv[1:7]
here = Path(__file__).resolve().parent
paths = []
for raw in _p16_lines(listing, "rb"):
    meta, path = raw.rstrip(b"\n").split(b"\t", 1)
    if meta.split()[1] == b"blob":
        paths.append(path)
nul = here / (Path(out).name + ".lsfiles.nul")
nul.write_bytes(b"\0".join(paths) + b"\0")
env = dict(os.environ, GIT=str(here / "lsfiles_stub.py"), F_LSFILES_LIST=str(nul))
proc = subprocess.run([sys.executable, "-B", checker, "--root", root, "--baseline", baseline, "--update-baseline", "--dry-run"], capture_output=True, text=True, check=False, env=env)  # nosec B603
Path(out).write_text(proc.stdout + ("\nSTDERR:\n" + proc.stderr if proc.stderr.strip() else ""), encoding="utf-8")
print(f"checker exit {proc.returncode}; output in {out}")
rows = []
for ln in proc.stdout.splitlines():
    m = re.match(r"DRY-RUN (\S+): (\d+) -> (\d+)", ln)
    if m:
        rows.append((m.group(1), int(m.group(2)), int(m.group(3))))
    elif "would write" in ln or "is current" in ln:
        print(ln.replace(str(here), "<forkF>"))
branch = {ln for ln in Path(branch_list).read_text(encoding="utf-8").split("\n") if ln}
old = json.loads(Path(baseline).read_text(encoding="utf-8"))["files"]
own = [r for r in rows if r[0] in branch]
other = [r for r in rows if r[0] not in branch]
raised = [r for r in other if r[2] > r[1]]
lowered = [r for r in other if 0 < r[2] < r[1]]
dropped = [r for r in other if r[2] == 0]
own_listed_before = [r for r in own if r[1] > 0]
print(f"baseline copy before: {len(old)} files, {sum(old.values())} lines")
print(f"entries changed {len(rows)}: the branch's own {len(own)} ({sum(r[2] for r in own)} lines; {len(own_listed_before)} of them already listed); others raised {len(raised)}, lowered {len(lowered)}, dropped {len(dropped)}")
print(f"own entries all under util/ad-hoc/: {all(r[0].startswith('util/ad-hoc/') for r in own)}")
for label, group in (("raised", raised), ("lowered", lowered), ("dropped", dropped)):
    for r in group:
        print(f"  {label}: {r[0]} {r[1]} -> {r[2]}")
