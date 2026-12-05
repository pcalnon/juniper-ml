# Archived 2026-10-29: Phase 16 review, round 16, Lane 16P-R16A (replay and re-derivation of round 15's generated pass, records, probes, the CodeQL fixer's empty-except rule and the G5 tool's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p06_rebuild_r15_archive.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R16A p06: each of round 15's 44 newly archived files against its source.

Strips the archiver's header lines (and the fixer's note) and compares to the source named in the header's
"scratch path"; prints the differing lines for any that are not byte-identical. Also compiles each archived file.

Usage: python3 p06_rebuild_r15_archive.py <x_cb11 util/ad-hoc> <r15 root> <r14 orch>
"""

import difflib
import re
import sys
from pathlib import Path

adhoc, r15, r14orch = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
pat = re.compile(r"^2026-10-28_phase16_(r15_[abo]|r14_o)_")
files = sorted(p for p in adhoc.iterdir() if pat.match(p.name))
print(len(files), "files")
HDR = ("# Archived ", "# Its own probe", "# Paths and ports inside", "# CodeQL fixes by")
srcdir = {"r15_a": r15 / "lane16PR15A", "r15_b": r15 / "lane16PR15B", "r15_o": r15 / "orch", "r14_o": r14orch}
same = 0
for p in files:
    t = p.read_text(encoding="utf-8")
    compile(t, str(p), "exec")
    key = pat.match(p.name).group(1)
    m = re.search(r"scratch path '([^']+)'", t)
    src = srcdir[key] / m.group(1)
    hdr = [ln for ln in t.splitlines(keepends=True)[:7] if ln.startswith(HDR)]
    body = "".join(ln for i, ln in enumerate(t.splitlines(keepends=True)) if not (i < 7 and ln.startswith(HDR)))
    s = src.read_text(encoding="utf-8")
    if body == s:
        same += 1
        continue
    print(f"--- {p.name} vs {src.relative_to(src.parents[1])} (header lines {len(hdr)})")
    for d in difflib.unified_diff(s.splitlines(), body.splitlines(), lineterm="", n=0):
        if d.startswith(("---", "+++")):
            continue
        print("   ", d[:200])
print("identical after header strip:", same, "of", len(files))
