# Archived 2026-10-25: Phase 16 review, round 5, Lane 16P-R5B (adversarial on round 4's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p06_sim_phase17_triage.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R5B p06: write a scratch copy of the freeze's ledger in which F-CANOPY-065's header ends ", FIXED).**", as
Phase 17's record of item 20 would make it, so the triage can be run on it; prints the header's old tail.

Usage: python3 -I p06_sim_phase17_triage.py <ledger in> <ledger out>
"""
import sys
from pathlib import Path

src, dst = Path(sys.argv[1]), Path(sys.argv[2])
lines = src.read_text(encoding="utf-8").split("\n")
hits = [i for i, ln in enumerate(lines) if ln.startswith("**F-CANOPY-065 ")]
assert len(hits) == 1, hits
i = hits[0]
old = lines[i]
print("old tail:", old[-200:])
assert old.endswith(").**"), old[-20:]
lines[i] = old[:-4] + "; FIXED by canopy#763, Phase 17).**"
dst.parent.mkdir(parents=True, exist_ok=True)
dst.write_text("\n".join(lines), encoding="utf-8")
print("wrote", dst)
