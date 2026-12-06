#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 6, Lane 16P-R6B (adversarial on round 5's changes, the provenance refs, the trio and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p08_sim_phase17.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R6B probe p08: a CONTROL copy of the frozen ledger with F-CANOPY-065's header marked
FIXED (what Phase 17 recording item 20 would do), written to ../sim/ledger_f065_fixed.md, so the
frozen triage script can print the post-Phase-17 counts.  The triage reads FIXED only in a header's
last 170 characters, so the marker goes just before the header's closing ``**``.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
src = (ROOT / "ext" / "ledger.md").read_text(encoding="utf-8")
m = re.search(r"^\*\*(F-CANOPY-065) — (.*?)\*\*", src, re.M | re.S)
assert m, "F-CANOPY-065 header not found"
print("header length:", len(m.group(0)), "| tail:", m.group(0)[-120:].replace("\n", " "))
end = m.end() - 2
out = src[:end] + " — FIXED by canopy#763 (control)" + src[end:]
(ROOT / "sim").mkdir(exist_ok=True)
(ROOT / "sim" / "ledger_f065_fixed.md").write_text(out, encoding="utf-8")
print("written: sim/ledger_f065_fixed.md")
