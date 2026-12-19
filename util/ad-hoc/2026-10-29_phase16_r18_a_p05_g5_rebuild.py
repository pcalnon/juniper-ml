# Archived 2026-10-29: Phase 16 review, round 18, Lane 16P-R18A (replay and re-derivation of round 17's generated pass, its template's assembly, records, probes and the G5 hand edit) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p05_g5_rebuild.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Rebuild the archived text of the hand-edited orchestrator script from its G5 marker line, and compare it with its
source below the archiver's header. Prints booleans and line numbers only (no home directory).

Usage: python3 p05_g5_rebuild.py <archived file> <source file>
"""

import sys
from pathlib import Path

arch, src = Path(sys.argv[1]), Path(sys.argv[2])
home = str(Path.home())
al = arch.read_text(encoding="utf-8").split("\n")
sl = src.read_text(encoding="utf-8").split("\n")
hdr = [k for k, x in enumerate(al[:6]) if x.startswith("# ")]
print("header lines (0-based):", hdr)
marker = [k for k, x in enumerate(al) if x.startswith("# Edited ") and "by hand for gate G5" in x]
print("marker lines (0-based):", marker)
m = al[marker[0]]
key = "as archived it read "
x = m[m.index(key) + len(key):]
print("marker text starts with a quote:", x.startswith('"'), "ends with quote-comma:", x.endswith('",'))
# the line the marker names
import re

num = int(re.search(r"line (\d+)'s", m).group(1))
edited = al[num - 1]
print(f"line {num} of the archived file is an f-string with Path.home():", edited.lstrip().startswith('f"') and "{Path.home()}" in edited)
ind = edited[: len(edited) - len(edited.lstrip(" "))]
# the edited line, back-derived to the archived form, against the marker's text
back = edited.lstrip(" ")[1:].replace("{Path.home()}", "<home>")
print("edited line back-derived equals the marker's text:", back == x)
rebuilt = ind + x.replace("<home>", home)
body = al[marker[0] + 1:]
body_rebuilt = list(body)
body_rebuilt[num - 1 - (marker[0] + 1)] = rebuilt
print("body (below the marker) rebuilt equals the source:", "\n".join(body_rebuilt) == "\n".join(sl))
# same with the marker removed: the archived text G5 refused, line numbers
pre = al[:marker[0]] + body_rebuilt
idx = [k + 1 for k, ln in enumerate(pre) if home in ln]
print("in the pre-edit archived text, lines holding the home directory:", idx)
idx_src = [k + 1 for k, ln in enumerate(sl) if home in ln]
print("in the source, lines holding the home directory:", idx_src)
# lines other than the named one that differ between the body and the source
diffs = [k + marker[0] + 2 for k, (a, b) in enumerate(zip(body, sl)) if a != b]
print("archived lines (1-based) differing from the source, besides length:", diffs, len(body) == len(sl))
