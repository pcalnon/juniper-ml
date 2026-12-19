#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA2/a2_gtmp_files_under.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork A2: are the files of the kept G-TMP branch count all under util/ad-hoc/?

usage: a2_gtmp_files_under.py <r34_gtmp_branch_count_4963cb52.txt>
Parses the listing lines ("<count>  <path>"), prints how many files and lines they hold, how many paths lie under
util/ad-hoc/ and any that do not, and whether each listed path exists at 4963cb52 (../ref_4963) and at 1e5ac104.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
rows = []
for line in Path(sys.argv[1]).read_text(encoding="utf-8").split("\n"):
    m = re.match(r"^\s+(\d+)\s+(\S+)$", line)
    if m:
        rows.append((int(m.group(1)), m.group(2)))
print("listed files", len(rows), "lines", sum(n for n, _ in rows))
out = [p for _, p in rows if not p.startswith("util/ad-hoc/")]
print("not under util/ad-hoc/:", out)
sub = [p for _, p in rows if p.count("/") != 2]
print("in a subdirectory of util/ad-hoc/ (or elsewhere):", sub)
for ref in ("ref_4963", "ref_1e5a"):
    missing = [p for _, p in rows if not (HERE.parent / ref / p).is_file()]
    print(ref, "missing:", missing)
ext = {}
for _, p in rows:
    ext[p.rsplit(".", 1)[-1]] = ext.get(p.rsplit(".", 1)[-1], 0) + 1
print("extensions:", ext)
