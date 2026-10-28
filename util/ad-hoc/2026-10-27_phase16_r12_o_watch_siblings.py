# Archived 2026-10-27: Phase 16 review, round 12, The orchestrator of round 12 (its reads: the merge states of the sibling PRs under the 2026-10-26 temp-directory rule, and pytest 9.2.0's exposure across the Juniper repos) (lane 'o').
# Its own probe, copied from the lane's scratch path 'watch_siblings.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Read-only monitor: poll the open sibling /tmp PRs; print one line per change; exit when every one is MERGED or CLOSED.

A line is printed when a PR's state, merge state, head or failing-check set changes. Failing checks are named so a red
run is never silent. Polls every 60 s (GitHub API rate).
"""

import json
import subprocess
import sys
import time

PRS = [
    ("juniper-data", 494),
    ("juniper-data-client", 244),
    ("juniper-cascor-worker", 217),
    ("juniper-canopy", 774),
]
BAD = ("FAILURE", "ERROR", "CANCELLED", "TIMED_OUT", "ACTION_REQUIRED", "STARTUP_FAILURE")


def read(repo, num):
    out = subprocess.run(
        ["gh", "pr", "view", str(num), "--repo", f"pcalnon/{repo}", "--json", "state,mergeStateStatus,headRefOid,statusCheckRollup,mergedAt,mergeCommit"],
        capture_output=True,
        text=True,
        timeout=60,
    )
    if out.returncode != 0:
        return None
    d = json.loads(out.stdout)
    failing = sorted({(c.get("name") or c.get("context") or "?") for c in d["statusCheckRollup"] if (c.get("conclusion") or c.get("state")) in BAD})
    pending = sum(1 for c in d["statusCheckRollup"] if (c.get("status") not in (None, "COMPLETED")) or c.get("state") in ("PENDING", "EXPECTED"))
    merged = d["mergeCommit"]["oid"][:8] if d.get("mergeCommit") else ""
    return (d["state"], d["mergeStateStatus"], d["headRefOid"][:8], tuple(failing), pending > 0, d.get("mergedAt") or "", merged)


last = {}
while True:
    done = 0
    for repo, num in PRS:
        try:
            cur = read(repo, num)
        except Exception as exc:  # transient: keep polling
            cur = None
            print(f"{repo}#{num}: poll error {type(exc).__name__}", flush=True)
        if cur is None:
            continue
        key = cur[:5]
        if last.get((repo, num)) != key:
            state, mss, head, failing, pending, merged_at, merged = cur
            extra = f" merged {merged_at} {merged}" if state == "MERGED" else ""
            fail = f" FAILING: {', '.join(failing)}" if failing else ""
            print(f"{repo}#{num}: {state} {mss} head={head} pending={pending}{fail}{extra}", flush=True)
            last[(repo, num)] = key
        if cur[0] in ("MERGED", "CLOSED"):
            done += 1
    if done == len(PRS):
        print("ALL DONE", flush=True)
        sys.exit(0)
    time.sleep(60)
