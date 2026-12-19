#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13A (replay and re-derivation of round 12's pass, records, probes, the G5 tool's ast change and p06's fix) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p03_merges.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13A probe 3: read-only gh GETs of the merges round 12's record lists since its launch.

Prints state, mergedAt and merge-commit sha for each PR; nothing else (no author lines, no emails).
"""

import json
import subprocess

PRS = [
    ("juniper-slacker", 1),
    ("juniper-data-client", 244),
    ("juniper-data", 494),
    ("juniper-canopy", 774),
    ("juniper-cascor-worker", 219),
    ("juniper-cascor-worker", 217),
    ("juniper-ml", 2376),
    ("juniper-ml", 2380),
    ("juniper-ml", 2379),
    ("juniper-ml", 2378),
    ("juniper-ml", 2381),
]

for repo, num in PRS:
    out = subprocess.run(
        ["gh", "pr", "view", str(num), "--repo", f"pcalnon/{repo}", "--json", "state,mergedAt,mergeCommit,headRefOid,title,createdAt"],
        capture_output=True,
        text=True,
    )
    if out.returncode != 0:
        print(f"{repo}#{num}: ERROR {out.stderr.strip()[:200]}")
        continue
    d = json.loads(out.stdout)
    mc = (d.get("mergeCommit") or {}).get("oid", "")
    print(f"{repo}#{num}: {d['state']} mergedAt={d['mergedAt']} merge={mc[:8]} head={d['headRefOid'][:8]} title={d['title'][:90]!r}")
