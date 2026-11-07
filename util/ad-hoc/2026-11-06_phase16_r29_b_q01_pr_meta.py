#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29B (adversarial on round 28's changes: O13 and C6 with v1.15.12 merged and the plan's arc told, h1025's step 7, round 27's and round 26's records as corrected, the nine pulls, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q01_pr_meta.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print number, state, created/merged times, merge commit, head and title of saved gh pr view JSON files."""
import json
import sys
from pathlib import Path

for p in sys.argv[1:]:
    d = json.loads(Path(p).read_text())
    mc = (d.get("mergeCommit") or {}).get("oid", "") or ""
    print(d["number"], d["state"], "created=" + str(d.get("createdAt")), "merged=" + str(d.get("mergedAt")),
          "mc=" + mc[:8], "head=" + (d.get("headRefOid") or "")[:8], "|", d.get("title", "")[:150])
