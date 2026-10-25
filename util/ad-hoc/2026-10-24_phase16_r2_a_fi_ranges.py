#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'fi_ranges.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R2A: for each failure-injection JSON given, print per injection the gap to the next request, the
first `tick` after the failure, and the tick's offset from the re-issue; then the ranges over the merge's
injections, split by kind, and over the parent's."""
import json
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


merge_rows, parent_rows = [], []
for path in sys.argv[1:]:
    d = json.loads(_p16_read(path, encoding="utf-8"))
    for leg in d["legs"]:
        for inj in leg["injections"]:
            after = inj["after"]
            gap = inj["gap_s"]
            if leg["label"] == "pacer":
                tick = next((a for a in after if a.get("reason") == "tick"), None)
                tick_dt = tick["dt_s"] if tick else None
                off = (tick_dt - gap) if tick else None
                row = (path.split("/")[-1][:30], inj["lane"], inj["kind"], gap, tick_dt, off)
                merge_rows.append(row)
            else:
                row = (path.split("/")[-1][:30], inj["lane"], inj["kind"], gap, None, None)
                parent_rows.append(row)
            print(leg["label"], row, inj.get("verdict"))

def rng(vals):
    vals = [v for v in vals if v is not None]
    return (min(vals), max(vals), len(vals)) if vals else None

print("merge all gaps", rng([r[3] for r in merge_rows]))
print("merge 500 gaps", rng([r[3] for r in merge_rows if r[2] == "500"]))
print("merge abort gaps", rng([r[3] for r in merge_rows if r[2] == "abort"]))
print("merge next-tick", rng([r[4] for r in merge_rows]))
print("merge tick-after-reissue", rng([r[5] for r in merge_rows]))
print("parent all gaps", rng([r[3] for r in parent_rows]))
print("parent 500 gaps", rng([r[3] for r in parent_rows if r[2] == "500"]))
print("parent abort gaps", rng([r[3] for r in parent_rows if r[2] == "abort"]))
print("parent metrics abort gaps", rng([r[3] for r in parent_rows if r[2] == "abort" and r[1] == "metrics"]))
