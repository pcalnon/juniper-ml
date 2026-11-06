# Archived 2026-11-06: Phase 16 review, round 28, Lane 16P-R28A (replay and re-derivation of round 27's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o archived twice, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'dpk_scan.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R28A: read detect-private-key's markers from the cached pre-commit-hooks copy (parsed by ast at run time,
so this file holds none of them) and report, for each given file, whether it holds any marker whole. Prints counts and
file names only.
Usage: python3 dpk_scan.py <detect_private_key.py> <file> [<file> ...]
"""

import ast
import sys
from pathlib import Path

tree = ast.parse(Path(sys.argv[1]).read_text(encoding="utf-8"))
markers = []
for node in ast.walk(tree):
    if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "BLACKLIST" for t in node.targets):
        markers = [elt.value for elt in node.value.elts]
print(f"{len(markers)} markers read")
hits = 0
for f in sys.argv[2:]:
    data = Path(f).read_bytes()
    found = sum(1 for m in markers if m in data)
    if found:
        hits += 1
        print(f"WHOLE MARKER ({found}): {f}")
print(f"{len(sys.argv) - 2} files scanned; {hits} with a whole marker")
