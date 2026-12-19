#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'plan_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: m -> _m.
"""Find O13's three places in the plan at two revisions: lines holding "who pulls the primaries" / "a primary checkout",
"Who pulls the primaries", and the A5 row's "who pulls them ruled 2026-11-03"; print their line numbers, whether the
three places' texts are identical between the revisions, and the A5 row's words on the trio's primaries.

    python3 plan_lines.py <plan at 8d553b41> <plan at 87181fed>
"""
import re
import sys
from pathlib import Path

a = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
b = Path(sys.argv[2]).read_text(encoding="utf-8").split("\n")
pats = {"who pulls the primaries": r"who pulls the primaries", "a primary checkout": r"a primary checkout",
        "Who pulls the primaries": r"Who pulls the primaries", "who pulls them ruled 2026-11-03": r"who pulls them ruled 2026-11-03"}
for label, rows in (("8d553b41", a), ("87181fed", b)):
    for name, p in pats.items():
        hits = [i + 1 for i, ln in enumerate(rows) if re.search(p, ln)]
        print(f"{label}: {name!r} at {hits}")
ta = {ln for ln in a if re.search("|".join(pats.values()), ln)}
tb = {ln for ln in b if re.search("|".join(pats.values()), ln)}
print("the lines holding the phrases are identical between the revisions:", ta == tb, f"({len(ta)} lines)")
for i, ln in enumerate(b):
    if re.search(r"who pulls them ruled 2026-11-03", ln):
        _m = re.search(r"O13 \(([^)]*\([^)]*\)[^)]*)", ln)
        k = ln.find("O13 (")
        print(f"87181fed:{i + 1} A5 row, O13 part: {ln[k:k + 420]}")
for i, ln in enumerate(b):
    if re.search(r"Who pulls the primaries", ln):
        print(f"87181fed:{i + 1}: {ln[:300]}")
for i, ln in enumerate(b):
    if re.search(r"who pulls the primaries", ln):
        k = ln.find("who pulls the primaries")
        print(f"87181fed:{i + 1}: ...{ln[max(0, k - 60):k + 340]}")
