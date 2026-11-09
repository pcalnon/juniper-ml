#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'blobs_from_raw.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R33B probe: from `git log --raw --no-abbrev --format='C %h %cI'` output, write one new-blob sha per
commit (for `git cat-file --batch-check`) and a map file commit -> blob.

Usage: python3 blobs_from_raw.py <raw.txt> <out_blobs.txt> <out_map.txt>
"""
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


raw, out_blobs, out_map = sys.argv[1:4]
cur = None
rows = []
for line in _p16_lines(raw, encoding="utf-8"):
    line = line.rstrip("\n")
    if line.startswith("C "):
        cur = line[2:]
    elif line.startswith(":"):
        parts = line.split()
        new_blob = parts[3]
        rows.append((cur, new_blob))
with open(out_blobs, "w", encoding="utf-8") as fh:
    for _c, b in rows:
        fh.write(b + "\n")
with open(out_map, "w", encoding="utf-8") as fh:
    for c, b in rows:
        fh.write(f"{c} {b}\n")
print(len(rows), "rows")
