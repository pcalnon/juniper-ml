# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17A (replay and re-derivation of round 16's generated pass, its template's assembly, records, probes and the CodeQL fixer's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p12_headers_tmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R17A probe 12: which archived files' archiver header lines name a /tmp path, grouped by round and lane.

The header is the run of lines starting '# Archived', '# Its own probe', '# Paths and ports', '# CodeQL fixes' at the
top of the file (after a shebang). A header line "names /tmp" when it contains '/tmp' (the substring) -- the same test
as a G-TMP literal is wider, so both are reported: the substring, and #2360's PATTERN imported from its checker copy.

Usage: python3 p12_headers_tmp.py <checker copy> <dir of archived files>
"""

import importlib.util
import re
import sys
from collections import Counter
from pathlib import Path

spec = importlib.util.spec_from_file_location("gtmp", sys.argv[1])
gtmp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gtmp)
HEAD = re.compile(r"^# (Archived |Its own probe|Paths and ports|CodeQL fixes)")
tally_sub, tally_pat = Counter(), Counter()
files = sorted(Path(sys.argv[2]).rglob("*.py"))
for f in files:
    lines = f.read_text(encoding="utf-8", errors="replace").split("\n")
    k = 1 if lines and lines[0].startswith("#!") else 0
    head = []
    while k < len(lines) and HEAD.match(lines[k]):
        head.append(lines[k])
        k += 1
    m = re.match(r"^(\d{4}-\d{2}-\d{2})_phase(1[26])_r(\d+)_([a-z0-9]+)_", f.name)
    key = f"{m.group(1)} phase{m.group(2)} r{m.group(3)} {m.group(4)}"
    if not head:
        print("NO HEADER:", f.name)
    if any("/tmp" in h for h in head):
        tally_sub[key] += 1
    if any(gtmp.PATTERN.search(h) for h in head):
        tally_pat[key] += 1
print("files scanned:", len(files))
print("header names /tmp (substring):", sum(tally_sub.values()), dict(sorted(tally_sub.items())))
print("header holds a G-TMP literal (PATTERN):", sum(tally_pat.values()), dict(sorted(tally_pat.items())))
