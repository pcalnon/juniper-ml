# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-A (replay and re-derivation) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p22_renumber_census.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-A probe 22: every occurrence of F-CANOPY-069..073 and of items 27..37 in the lines the freeze added
(Phase 16 and the eight edits), with its line number in the frozen ledger and 90 characters of context.

Also lists ranges such as "F-CANOPY-070 to -073", "F-CANOPY-071 to -073", "items 18-21", "items 0 to 34" and
"-07x" shorthand ("F-CANOPY-070, -072 and -073")."""
import re
import sys
from pathlib import Path

S = Path(sys.argv[1])
diff = (S / "ledger_diff.txt").read_text().splitlines()
# map added lines to new-file line numbers
rows = []
new_ln = 0
for l in diff:
    m = re.match(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@", l)
    if m:
        new_ln = int(m.group(1)) - 1
        continue
    if l.startswith("+++") or l.startswith("---"):
        continue
    if l.startswith("+"):
        new_ln += 1
        rows.append((new_ln, l[1:]))
    elif l.startswith("-"):
        continue
    else:
        new_ln += 1

FID = re.compile(r"F-CANOPY-0(69|7[0-3])((?:,? (?:and |to )?-0(?:69|7\d))*)")
SHORT = re.compile(r"(?<![\w-])-0(69|7[0-3])\b")
ITEM = re.compile(r"\b(?:[Ii]tems?)\s+(\d+)((?:(?:,|, and| and| to|–|-)\s*\d+)*)")
NUMITEM = re.compile(r"^(\s*)(3[5-7])\.\s")
out = []
for ln, text in rows:
    for m in FID.finditer(text):
        out.append((ln, "FID", m.group(0), text[max(0, m.start() - 80):m.end() + 60]))
    for m in SHORT.finditer(text):
        # shorthand ids like "-073" not preceded by F-CANOPY on the same token
        pre = text[max(0, m.start() - 14):m.start()]
        if "F-CANOPY" in pre:
            continue
        out.append((ln, "SHORT", m.group(0), text[max(0, m.start() - 80):m.end() + 40]))
    for m in ITEM.finditer(text):
        nums = [int(x) for x in re.findall(r"\d+", m.group(0))]
        if any(27 <= n <= 37 for n in nums) or ("to" in m.group(0) and max(nums) >= 27):
            out.append((ln, "ITEM", m.group(0), text[max(0, m.start() - 80):m.end() + 60]))
    m = NUMITEM.match(text)
    if m:
        out.append((ln, "NEWITEM", m.group(2), text[:120]))
for ln, kind, tok, ctx in out:
    print(f"{ln:6} {kind:7} {tok!r:32} | {' '.join(ctx.split())}")
print("total", len(out))
