#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2B (adversarial on round 1's changes, the handoff chain and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p04_manual_sentences.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2B probe 04: which of F-CANOPY-071's / item 36's manual sentences exist in each canopy release.

Reads man_<rev>.md (git show <rev>:docs/USER_MANUAL.md) and qs_<rev>.md (the demo quick start) from this
directory. For each sentence, prints the first line number where it occurs at each revision, or '-' when absent.
Positive control: the manual's title line must be found at every revision.
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVS = ["v0.5.0", "v0.6.0", "v0.7.0", "v0.8.0", "v0.8.1", "v0.9.0", "afed"]
NEEDLES = {
    "fast-updates-1s": r"\*\*Fast Updates\*\* \(1 second\): Status indicators, training metrics",
    "slow-updates-5s": r"\*\*Slow Updates\*\* \(5 seconds\): Network topology, decision boundaries, dataset",
    "store-every-second": r"Store updated every second",
    "<100ms latency": r"<100ms latency",
    "<100ms metric updates": r"<100ms for metric updates",
    "dot Standby": r"Standby",
    "dot Active": r"\bActive\b",
    "staged dataset (step 5)": r"starts on the staged dataset",
    "commas or spaces": r"commas or spaces",
    "CONTROL title": r"^# ",
}

for name, pat in NEEDLES.items():
    row = []
    for rev in REVS:
        p = HERE / f"man_{rev}.md"
        if not p.exists():
            row.append("n/a")
            continue
        hit = "-"
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if re.search(pat, line):
                hit = str(i)
                break
        row.append(hit)
    print(f"{name:26s} " + "  ".join(f"{r}:{h}" for r, h in zip(REVS, row)))

for rev in ("v0.5.0", "afed"):
    p = HERE / f"qs_{rev}.md"
    if p.exists():
        hits = [str(i) for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1) if "<100ms latency" in line]
        print(f"quick start <100ms latency at {rev}: lines {hits}")
