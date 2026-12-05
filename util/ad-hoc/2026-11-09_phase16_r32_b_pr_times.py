#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32B (adversarial on round 31's changes: the bounding and the dating, the count #2360 owes, O13 and the 14:25Z pull, the trio route, the G5 account, the banners and r31f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'pr_times.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R32B: read juniper-ml PRs' state, mergedAt, closedAt, createdAt, merge commit, head and file count by gh.

Usage: python3 pr_times.py <out_file> <pr> [<pr> ...]
Prints no author, no email address: only the listed fields.
"""
import json
import subprocess
import sys

out = sys.argv[1]
rows = []
for pr in sys.argv[2:]:
    r = subprocess.run(
        ["gh", "pr", "view", pr, "--repo", "pcalnon/juniper-ml", "--json",
         "number,state,createdAt,mergedAt,closedAt,mergeCommit,headRefOid,headRefName,changedFiles,title"],
        capture_output=True, text=True, check=False)
    if r.returncode != 0:
        rows.append(f"#{pr}: ERROR {r.stderr.strip()[:200]}")
        continue
    d = json.loads(r.stdout)
    mc = (d.get("mergeCommit") or {}).get("oid", "")
    rows.append(f"#{d['number']}: {d['state']} created={d['createdAt']} merged={d['mergedAt']} closed={d['closedAt']} "
                f"merge={mc[:8]} head={d['headRefOid'][:8]} branch={d['headRefName']} files={d['changedFiles']} "
                f"title={d['title'][:90]}")
with open(out, "w", encoding="utf-8") as fh:
    fh.write("\n".join(rows) + "\n")
print("\n".join(rows))
