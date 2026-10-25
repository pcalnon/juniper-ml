#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4B (adversarial on round 3's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p16_g5_forms.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; dropped import(s): re (from `import re`).
"""Lane 16P-R4B probe 16: the G5 rewrite's changes to the 2026-10-10 probes, from git diff -U0 a0c731e2 45f3281f.

Counts: files changed; added marker lines; added `from pathlib import Path` lines; added assignment lines by form
(`str(Path.home()) + "/..."` versus `Path.home() / "..."`); removed lines; and any added line of another shape.
Checks the ledger's "74 of the 77 ... the other 3 ... `from pathlib import Path` to 48 of them" and "70".
"""
import sys
from pathlib import Path

D = Path(sys.argv[1]) / "freeze"
cur = None
files = set()
marker = imp = s_form = p_form = other = removed = 0
others = []
for ln in (D / "g5_diff_a0c7_45f3.diff").read_text(encoding="utf-8").splitlines():
    if ln.startswith("+++ b/"):
        cur = ln[6:]
        continue
    if ln.startswith(("---", "diff ", "index ", "@@")):
        continue
    if ln.startswith("+"):
        files.add(cur)
        body = ln[1:]
        if body.startswith("# Rewritten 2026-10-24 for gate G5"):
            marker += 1
        elif body.strip() == "from pathlib import Path":
            imp += 1
        elif "str(Path.home()) + " in body:
            s_form += 1
        elif "Path.home() / " in body:
            p_form += 1
        else:
            other += 1
            others.append((cur, body[:120]))
    elif ln.startswith("-"):
        removed += 1
print("files changed:", len(files))
print("marker lines:", marker, " import lines:", imp, " str(Path.home()) + form:", s_form, " Path.home() / form:", p_form)
print("removed lines:", removed, " other added lines:", other)
for o in others[:10]:
    print("   ", o)
