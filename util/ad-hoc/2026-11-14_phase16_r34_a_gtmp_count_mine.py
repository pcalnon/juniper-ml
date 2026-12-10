#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'gtmp_count_mine.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A: an independent count of gate G-TMP's literal lines over the PR's paths at a commit.

It imports main's checker (a scratch copy of util/tmp_path_literal_check.py at 187e3258) only for literal_lines() and
in_scope(), and applies them to the files of an extracted tree that the PR's path list names, against main's baseline
(a scratch copy): a file counts when its literal lines exceed its baseline entry (0 when unlisted). It runs no git and
writes nothing. Prints the files and lines over the baseline, split into the round passes (by name), the archived
review scripts (…phase16_r<N>_… or the 2026-10-10 probes are NOT separated here), and the rest; and each pass file's count
when asked with --passes.

usage: gtmp_count_mine.py <checker copy> <baseline copy> <tree root> <pr paths file> [--passes]
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("chk", sys.argv[1])
chk = importlib.util.module_from_spec(spec)
sys.modules["chk"] = chk
spec.loader.exec_module(chk)
base = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))["files"]
root = Path(sys.argv[3])
paths = [p for p in Path(sys.argv[4]).read_text(encoding="utf-8").split("\n") if p]
show = "--passes" in sys.argv
PASS = re.compile(r"_ledger_round\d+(?:_prelaunch)?_corrections\.py$|2026-10-10_.*corrections.*\.py$")
tot_f = tot_l = pass_f = pass_l = 0
outside = []
rows = []
for rel in paths:
    if not chk.in_scope(rel):
        continue
    f = root / rel
    if not f.is_file():
        continue
    n = len(chk.literal_lines(f.read_bytes()))
    if n > base.get(rel, 0):
        tot_f += 1
        tot_l += n
        if not rel.startswith("util/ad-hoc/"):
            outside.append(rel)
        if PASS.search(rel):
            pass_f += 1
            pass_l += n
            rows.append((rel, n))
print(f"{root}: over the baseline: {tot_l} lines in {tot_f} files; named *_corrections*.py: {pass_l} in {pass_f}; not under util/ad-hoc/: {len(outside)}")
if show:
    for rel, n in rows:
        print(f"  {n:4d} {rel}")
