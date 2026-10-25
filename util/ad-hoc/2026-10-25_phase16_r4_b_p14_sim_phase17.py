#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4B (adversarial on round 3's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p14_sim_phase17.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4B probe 14: simulate Phase 17 recording item 20 (F-CANOPY-065 FIXED) on a copy of the freeze's ledger.

Writes sim/ledger_phase17_sim.md, where F-CANOPY-065's bold header gains "; FIXED by canopy#763 ... (Phase 17)" before
its closing ")**", so FIXED falls in the header's last 170 characters, which is all the triage reads. Prints the
header's tail before and after. Run the freeze's e2e_finding_triage.py --note on the output.
"""
import re
import sys
from pathlib import Path

D = Path(sys.argv[1])
src = (D / "freeze/ledger.md").read_text(encoding="utf-8")
lines = src.splitlines(keepends=True)
idx = [i for i, ln in enumerate(lines) if re.match(r"\*\*F-CANOPY-065 — ", ln)]
print("F-CANOPY-065 header lines:", [i + 1 for i in idx])
i = idx[0]
ln = lines[i].rstrip("\n")
print("tail before:", ln[-170:])
assert ln.endswith(")**") or ln.endswith(").**"), ln[-20:]
cut = ln.rfind(")")
new = ln[:cut] + "; FIXED by canopy#763, verified live 2026-10-21, Phase 17" + ln[cut:]
lines[i] = new + "\n"
print("tail after: ", new[-170:])
out = D / "sim"
out.mkdir(exist_ok=True)
(out / "ledger_phase17_sim.md").write_text("".join(lines), encoding="utf-8")
