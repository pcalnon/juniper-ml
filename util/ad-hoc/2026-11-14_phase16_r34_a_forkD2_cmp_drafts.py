#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkD2/cmp_drafts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork D2 of Lane 16P-R34A: compare each of round 33's kept fork drafts (orch/fork_drafts/) with its working copy
in orch/, printing both files' sizes and UTC modification times and whether they are byte-equal, and writing a
unified diff (context 0) of each pair that differs into this script's directory as diff_<name>.txt.

usage: cmp_drafts.py <tmp/phase16-round33/orch>
"""
import datetime as dt
import difflib
import os
import sys
from pathlib import Path

orch = Path(sys.argv[1])
here = Path(__file__).resolve().parent


def stamp(p):
    st = os.stat(p)
    return dt.datetime.fromtimestamp(st.st_mtime, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z", st.st_size


for kept in sorted((orch / "fork_drafts").iterdir()):
    work = orch / kept.name
    kt, ks = stamp(kept)
    if not work.exists():
        print(f"{kept.name}: kept {ks} bytes {kt}; NO working copy in orch/")
        continue
    wt, ws = stamp(work)
    a, b = kept.read_bytes(), work.read_bytes()
    if a == b:
        print(f"{kept.name}: EQUAL  kept {ks} bytes {kt}; working {ws} bytes {wt}; same mtime {kt == wt}")
        continue
    al = a.decode("utf-8").split("\n")
    bl = b.decode("utf-8").split("\n")
    diff = list(difflib.unified_diff(al, bl, "fork_drafts/" + kept.name, "orch/" + kept.name, n=0, lineterm=""))
    hunks = sum(1 for d in diff if d.startswith("@@"))
    out = here / f"diff_{kept.name}.txt"
    out.write_text("\n".join(diff) + "\n", encoding="utf-8")
    print(f"{kept.name}: DIFFER kept {ks} bytes {kt}; working {ws} bytes {wt}; {len(al)} -> {len(bl)} lines, {hunks} hunks -> {out.name}")
st = os.stat(orch / "fork_drafts")
print("fork_drafts/ directory mtime:", dt.datetime.fromtimestamp(st.st_mtime, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
