# Archived 2026-10-27: Phase 16 review, round 12, The orchestrator of round 12 (its reads: the merge states of the sibling PRs under the 2026-10-26 temp-directory rule, and pytest 9.2.0's exposure across the Juniper repos) (lane 'o').
# Its own probe, copied from the lane's scratch path 'open_siblings.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Read-only: for each still-open 2026-10-26 /tmp PR, print its last commits, merge state and check buckets."""

import json
import subprocess

PRS = [
    ("juniper-ml", 2360),
    ("juniper-canopy", 774),
    ("juniper-slacker", 1),
    ("juniper-data", 494),
    ("juniper-data-client", 244),
    ("juniper-cascor-worker", 217),
]

for repo, num in PRS:
    out = subprocess.run(
        ["gh", "pr", "view", str(num), "--repo", f"pcalnon/{repo}", "--json", "state,mergeStateStatus,headRefOid,commits,statusCheckRollup,autoMergeRequest,updatedAt"],
        capture_output=True,
        text=True,
    )
    if out.returncode != 0:
        print(f"{repo}#{num}: ERROR {out.stderr.strip()[:200]}")
        continue
    d = json.loads(out.stdout)
    buckets = {}
    failing = []
    for c in d["statusCheckRollup"]:
        s = c.get("conclusion") or c.get("state") or c.get("status")
        buckets[s] = buckets.get(s, 0) + 1
        if s in ("FAILURE", "ERROR", "CANCELLED", "TIMED_OUT"):
            failing.append(c.get("name") or c.get("context"))
    print(f"{repo}#{num}: {d['state']} {d['mergeStateStatus']} head={d['headRefOid'][:8]} updated={d['updatedAt']} automerge={bool(d['autoMergeRequest'])} checks={buckets}")
    for f in failing:
        print(f"    FAILING: {f}")
    for c in d["commits"][-3:]:
        authors = ",".join(a.get("login") or a.get("name") or "?" for a in c["authors"])
        print(f"    {c['oid'][:8]} {c['committedDate']} [{authors}] {c['messageHeadline'][:100]}")
