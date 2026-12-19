#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4B (adversarial on round 3's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p20_rerun_coverage.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4B probe 20: which carried 2026-10-10 checks did Phase 16's own rounds re-run?

Searches the three Phase 16 round report archives (freeze/round{1,2,3}_reports.md) for each carried check's
markers, and prints the matching lines (trimmed), so "this phase's rounds did not repeat them" can be judged per
check, and checks the new bullet does not list can be found.
"""
import re
import sys
from pathlib import Path

D = Path(sys.argv[1]) / "freeze"
checks = {
    "instruments selftest 28/28": r"28 of 28|28/28|instruments_selftest|28 known",
    "push-order known answers": r"push_order_repair|known answers.{0,40}(push|re-typed|dropped)|exit(s|ing)? 2 on",
    "handler classification 80/55": r"\b80\b.{0,60}\b55\b|handler.{0,40}(gate|modulus).{0,60}(disagree|80|55)|disagrees",
    "clientside hashes": r"clientside.{0,40}(hash|39)|39 clientside",
    "route 12-686 ms": r"12[–-]686|686 ms",
    "scratch-app T-apply": r"scratch[- ]app|400 ms",
    "replay medians": r"[Rr]eplay\.? .{0,40}[Mm]edian|median 8|8 aligned",
    "release trace selftest 7/7": r"7/7|7 of 7",
}
for name in ("round1_reports.md", "round2_reports.md", "round3_reports.md"):
    text = (D / name).read_text(encoding="utf-8").splitlines()
    print("====", name)
    for label, pat in checks.items():
        hits = [(i, ln.strip()[:170]) for i, ln in enumerate(text, 1) if re.search(pat, ln)]
        print(f"  {label}: {len(hits)}")
        for h in hits[:3]:
            print(f"      :{h[0]} {h[1]}")
