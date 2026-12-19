#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'baseline_vs_pr.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Lane 16P-R34A: main's G-TMP baseline at 187e3258 against the PR's paths at the freeze.

Prints the baseline's size (files, summed lines, files under util/ad-hoc/, of them dated), the PR's status counts,
and every PR path the baseline lists (with its baseline count and the PR's status for it), i.e. whether "main's
baseline lists none of this branch's files" holds.
"""
import json
import re
import sys
from collections import Counter


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()

def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


base = json.loads(_p16_read(sys.argv[1], encoding="utf-8"))
files = base["files"] if "files" in base else base
print("baseline top-level keys:", sorted(base.keys()) if isinstance(base, dict) else type(base))
n_files = len(files)
n_lines = sum(v if isinstance(v, int) else v.get("count", v.get("lines", 0)) for v in files.values())
adhoc = [k for k in files if k.startswith("util/ad-hoc/")]
dated = [k for k in adhoc if re.match(r"util/ad-hoc/\d{4}-\d{2}-\d{2}_", k)]
print(f"baseline: {n_files} files, {n_lines} lines; under util/ad-hoc/: {len(adhoc)}; dated: {len(dated)}")
status = {}
for ln in _p16_lines(sys.argv[2], encoding="utf-8"):
    parts = ln.rstrip("\n").split("\t")
    status[parts[-1]] = parts[0]
print("PR paths:", len(status), dict(Counter(s[0] for s in status.values())))
shared = sorted(set(files) & set(status))
print("PR paths that main's baseline lists:", len(shared))
for p in shared:
    print("  ", status[p], files[p], p)
