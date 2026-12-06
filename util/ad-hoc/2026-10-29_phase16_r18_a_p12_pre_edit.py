# Archived 2026-10-29: Phase 16 review, round 18, Lane 16P-R18A (replay and re-derivation of round 17's generated pass, its template's assembly, records, probes and the G5 hand edit) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p12_pre_edit.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Write the pre-edit archived text of round 17's hand-edited orchestrator script (the archiver's three header lines,
taken from the archived file, over its source) into <out>/util/ad-hoc/, for the G5 gate and the rewrite tool.

Usage: python3 p12_pre_edit.py <archived file> <source file> <out root>
"""

import sys
from pathlib import Path

arch, src, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
hdr = arch.read_text(encoding="utf-8").split("\n")[:3]
text = "\n".join(hdr) + "\n" + src.read_text(encoding="utf-8")
d = out / "util" / "ad-hoc"
d.mkdir(parents=True, exist_ok=True)
(d / arch.name).write_text(text, encoding="utf-8")
print("wrote", arch.name, "lines", len(text.split("\n")))
