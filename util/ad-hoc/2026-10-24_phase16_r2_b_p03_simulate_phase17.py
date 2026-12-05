#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2B (adversarial on round 1's changes, the handoff chain and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p03_simulate_phase17.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2B probe 03: simulate Phase 17's one count-moving edit (F-CANOPY-065 recorded FIXED) on a copy of
the frozen ledger, so the triage's post-Phase-17 figures can be re-derived.

Writes ledger_486_phase17sim.md beside this script. The header of F-CANOPY-065 (line given in f065_line.txt) has
its trailing ").**" replaced by "; FIXED by canopy#763 (Phase 17)).**". Prints the header's last 220 chars before
and after, and refuses unless exactly one header line was changed.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
lines = (HERE / "ledger_486.md").read_text(encoding="utf-8").split("\n")
n = int((HERE / "f065_line.txt").read_text().strip())
idx = n - 1
hdr = lines[idx]
assert hdr.startswith("**F-CANOPY-065 "), hdr[:40]
print("BEFORE tail:", hdr[-220:])
assert hdr.endswith(").**"), hdr[-10:]
lines[idx] = hdr[: -len(").**")] + "; FIXED by canopy#763 (Phase 17)).**"
print("AFTER  tail:", lines[idx][-220:])
out = HERE / "ledger_486_phase17sim.md"
out.write_text("\n".join(lines), encoding="utf-8")
print("wrote", out)
