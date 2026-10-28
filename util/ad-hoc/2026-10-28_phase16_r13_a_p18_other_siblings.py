#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13A (replay and re-derivation of round 12's pass, records, probes, the G5 tool's ast change and p06's fix) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p18_other_siblings.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13A probe 18: read-only gh GETs of the other five sibling temp-directory PRs (state, mergedAt, merge commit)."""

import json
import subprocess

for repo, num in (("juniper-recurrence", 225), ("juniper-deploy", 263), ("juniper-k8s", 14), ("juniper-cascor", 728), ("juniper-cascor-client", 187)):
    out = subprocess.run(["gh", "pr", "view", str(num), "--repo", f"pcalnon/{repo}", "--json", "state,mergedAt,mergeCommit"], capture_output=True, text=True)
    if out.returncode != 0:
        print(f"{repo}#{num}: ERROR {out.stderr.strip()[:160]}")
        continue
    d = json.loads(out.stdout)
    print(f"{repo}#{num}: {d['state']} mergedAt={d['mergedAt']} merge={(d.get('mergeCommit') or {}).get('oid', '')[:8]}")
