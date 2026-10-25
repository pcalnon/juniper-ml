#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3B (adversarial on round 2's changes, the handoff chain and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p08_simulate_phase17.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R3B: simulate Phase 17 recording item 20 (F-CANOPY-065 FIXED) on a copy of the frozen ledger."""
from pathlib import Path

OUT = Path(__file__).resolve().parent / "out"
text = (OUT / "ledger_5b6f.md").read_text(encoding="utf-8")
lines = text.split("\n")
n = 0
for i, ln in enumerate(lines):
    if ln.startswith("**F-CANOPY-065 ") and ln.endswith("OPEN).**"):
        lines[i] = ln[: -len("OPEN).**")] + "FIXED by canopy#763, Phase 17).**"
        n += 1
print("headers changed:", n)
(OUT / "ledger_sim_phase17.md").write_text("\n".join(lines), encoding="utf-8")
