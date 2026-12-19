#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkD2/sweep_living_hits.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork D2 of Lane 16P-R34A: classify the LIVING hits of round 33's citation sweep outputs by where they stand.

For each r33_para_sweep_<class>_<tag>.txt in the orch directory, read its "== living" section and bucket each hit
(`path:start-end: …snippet…`) as: the ledger's Phase 16 Consensus record (a line range given as argv), the ledger
elsewhere, h1025, the parent, the PR body draft, or the archive record. Prints a count table, and with --show the
hits outside the Consensus record (snippet cut to <cut> characters).

usage: sweep_living_hits.py <orch dir> <tag: trial1|final> <consensus first line> <consensus last line> [--show] [--cut N] [--only class,class]
"""
import re
import sys
from pathlib import Path

orch, tag, c1, c2 = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
show = "--show" in sys.argv
cut = int(sys.argv[sys.argv.index("--cut") + 1]) if "--cut" in sys.argv else 260
only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
HIT = re.compile(r"^(\S+?):(\d+)-(\d+): (.*)$")


def bucket(path, a, b):
    if path.endswith("E2E-VALIDATION-EVIDENCE.md"):
        return "ledger-consensus" if (a >= c1 and b <= c2) else "ledger-other"
    if path.endswith("items-35-37-next.md"):
        return "h1025"
    if path.endswith("canopy-consolidated.md"):
        return "parent"
    if path.endswith("phase16_pr_body_draft.md"):
        return "pr-draft"
    if path.endswith("probe_archive_runs.md"):
        return "archive-record"
    return "other"


total = {}
for f in sorted(orch.glob(f"r33_para_sweep_*_{tag}.txt")):
    cls = f.name[len("r33_para_sweep_"):-len(f"_{tag}.txt")]
    if only and cls not in only:
        continue
    living = True
    counts = {}
    rows = []
    for ln in f.read_text(encoding="utf-8").split("\n"):
        if ln.startswith("== handoffs"):
            living = False
        if not living:
            continue
        m = HIT.match(ln)
        if not m:
            continue
        b = bucket(m.group(1), int(m.group(2)), int(m.group(3)))
        counts[b] = counts.get(b, 0) + 1
        if b != "ledger-consensus":
            rows.append((b, m.group(2), m.group(3), m.group(4)))
    print(f"{cls}: {counts}")
    for k, v in counts.items():
        total[k] = total.get(k, 0) + v
    if show:
        for b, a, e, s in rows:
            print(f"    [{b} :{a}-{e}] {s[:cut]}")
print("TOTAL", total)
