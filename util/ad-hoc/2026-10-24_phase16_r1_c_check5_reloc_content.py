#!/usr/bin/env python3
# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-C (records, consistency, conventions and hygiene) (lane 'c').
# Its own probe, copied from the lane's tmpfs scratch path 'check5_reloc_content.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 3 open() closed, 1 unused import(s), 0 unread global(s) renamed.
"""For every MOVED/UNCHANGED dashboard_manager.py row in the relocation JSONL, compare the cited line
range's content at 25c5c887 with the relocated range's content at afed03f0 (both files saved beforehand).
Rows whose ledger context says the reference was read at another commit are still compared, and flagged."""
import json
import os


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()

def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


D = os.path.dirname(os.path.abspath(__file__))
old = _p16_read(os.path.join(D, "canopy_dm_25c5.py"), encoding="utf-8").split("\n")
new = _p16_read(os.path.join(D, "canopy_dm_afed.py"), encoding="utf-8").split("\n")
same = diff = 0
for i, line in enumerate(_p16_lines(os.path.join(D, "p16port", "relocation_25c5c887_to_afed03f0.jsonl"), encoding="utf-8"), 1):
    r = json.loads(line)
    if not r["file"].endswith("dashboard_manager.py") or r["status"] not in ("MOVED", "UNCHANGED"):
        continue
    a, b = r["old"]
    na, nb = r["new"]
    o = old[a - 1:b]
    n = new[na - 1:nb]
    if o == n:
        same += 1
    else:
        diff += 1
        print(f"row {i}: {a}-{b} -> {na}-{nb} CONTENT DIFFERS")
print("dashboard_manager.py rows with identical content:", same, " differing:", diff)
