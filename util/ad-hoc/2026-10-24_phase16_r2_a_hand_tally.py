#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'hand_tally.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R2A: tally the relocation JSONL by status and file, and list the rows the port README names as
misattributed, to re-derive the ledger's hand reading (99 at the merge: 37 moved, 62 unchanged; 19 elsewhere;
15 renderer) independently of the fork."""
import json
import sys
from collections import Counter


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


rows = [json.loads(ln) for ln in _p16_lines(sys.argv[1], encoding="utf-8") if ln.strip().startswith("{")]
print("rows:", len(rows), Counter(r["status"] for r in rows))
sk = [r for r in rows if r["status"] == "SKIPPED"]
print("SKIPPED by kind:", Counter("renderer" if (r.get("file") or "").endswith(".js") else f"rev={r['rev']}" for r in sk))
for i, r in enumerate(rows, 1):
    f = r.get("file")
    old = r["old"]
    tag = None
    if f == "CHANGELOG.md" and old in ([474, 474], [2500, 2500], [4747, 4750], [4761, 4761]):
        tag = "README: CHANGELOG misattribution (parent dm)"
    if f == "metrics_panel.py" and old in ([474, 474], [2500, 2500], [4747, 4750], [4761, 4761]):
        tag = "README: metrics_panel misattribution (parent dm)"
    if f == "dashboard_manager.py" and old in ([3527, 3529], [3748, 3750]):
        tag = "README: read at a tag"
    if f == "canopy_constants.py" and old == [476, 491]:
        tag = "README: pre-#731 citation"
    if r["rev"] not in ("25c5c887",) and r["status"] in ("MOVED", "UNCHANGED"):
        tag = (tag or "") + f" [rev {r['rev']}]"
    if f == "dashboard_manager.py" and old == [175, 175]:
        tag = "README: manual :175 as dm"
    if f == "DEMO_MODE_QUICK_START.md" and old == [157, 162]:
        tag = "README: manual :157-162 as quick start"
    if ":966" in str(r["rev"]):
        tag = "README: rev :966"
    if tag:
        print(f"row {i:3}: {r['status']:9} {f}:{old} rev={r['rev']} -> {r.get('new')}  {tag}")
