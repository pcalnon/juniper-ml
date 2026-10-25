#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3A (replay and re-derivation of round 2's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'landing_sets.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Which 2026-10-10 util/ad-hoc files and drafts are new on the branch (absent at f694a450), and which drafts are
unchanged against 1c38266a (the 2026-10-10 work's last commit) and a0c731e2.

Usage: landing_sets.py <blobs_dir>
"""
import sys
from pathlib import Path

d = Path(sys.argv[1])


def load(name):
    out = {}
    for line in (d / f"ml_{name}.txt").read_text(encoding="utf-8").splitlines():
        oid, _, path = line.partition(" ")
        out[path] = oid
    return out


f694, t5b6, t1c38, ta0c7 = load("f694a450"), load("5b6fdb57"), load("1c38266a"), load("a0c731e2")
adhoc = sorted(p for p in t5b6 if p.startswith("util/ad-hoc/2026-10-10_"))
new = [p for p in adhoc if p not in f694]
old = [p for p in adhoc if p in f694]
print("2026-10-10 ad-hoc files at the freeze:", len(adhoc), "new on the branch:", len(new), "already on main:", len(old))
for p in old:
    print("   on main:", p)
cats = {"probes": 0, "passes": 0, "other": []}
for p in new:
    n = p.split("/")[-1]
    if n.startswith("2026-10-10_phase12_r") and n[len("2026-10-10_phase12_r")].isdigit():
        cats["probes"] += 1
    elif n.startswith("2026-10-10_phase12_ledger_round"):
        cats["passes"] += 1
    else:
        cats["other"].append(n)
print("new probes:", cats["probes"], "new passes:", cats["passes"], "new other:", len(cats["other"]))
for n in cats["other"]:
    print("   ", n)
drafts = sorted(p for p in t5b6 if p.startswith("reports/e2e-canopy-2026-09-02/drafts/"))
d_new = [p for p in drafts if p not in f694]
print("drafts new on the branch:", len(d_new))
b1010 = [p for p in d_new if p.split("/")[-1].startswith(("lane12A1", "lane12A2", "lane12A3", "lane12B1", "lane12B2", "lane12R"))]
print("2026-10-10 briefs (lane12{A1,A2,A3,B1,B2}_ and lane12R*):", len(b1010))
same1c = sum(t5b6[p] == t1c38.get(p) for p in b1010)
samea0 = sum(t5b6[p] == ta0c7.get(p) for p in b1010)
print("   unchanged against 1c38266a:", same1c, " against a0c731e2:", samea0)
for p in d_new:
    if p not in b1010:
        print("   other new draft:", p.split("/")[-1], "| same as 1c38266a:", t5b6[p] == t1c38.get(p))
