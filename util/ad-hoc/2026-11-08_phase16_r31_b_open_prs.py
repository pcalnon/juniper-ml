#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31B (adversarial on round 30's changes: the G5 account, the G-TMP step and the count #2360 owes, the sweep's selection, item 29, the primaries since the freeze, the banners and r30f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'open_prs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""List juniper-ml's open PRs (number, head ref, file count) and those sharing a path with #2360, by gh GETs.

Lane 16P-R31B probe. Read-only: `gh pr list` and `gh api` GETs. Prints no author, no email address.
"""

import json
import subprocess
from datetime import datetime, timezone

REPO = "pcalnon/juniper-ml"


def gh(*args):
    return subprocess.run(["gh", *args], capture_output=True, text=True, check=True).stdout


def pr_files(n):
    out = gh("api", "--paginate", f"repos/{REPO}/pulls/{n}/files", "--jq", ".[].filename")
    return [ln for ln in out.splitlines() if ln]


def main():
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    prs = json.loads(gh("pr", "list", "--repo", REPO, "--state", "open", "--limit", "300", "--json", "number,headRefName,isDraft,createdAt"))
    mine = set(pr_files(2360))
    total_paths, distinct = 0, set()
    shared = []
    for pr in sorted(prs, key=lambda p: p["number"]):
        files = pr_files(pr["number"])
        total_paths += len(files)
        distinct.update(files)
        common = sorted(mine & set(files)) if pr["number"] != 2360 else []
        if common:
            shared.append((pr["number"], common))
    print(f"at {now}: open PRs {len(prs)}; paths by PR {total_paths}; distinct {len(distinct)}")
    heads = [p["headRefName"] for p in prs]
    print("from docs/canopy-e2e-phase16:", "docs/canopy-e2e-phase16" in heads)
    print(f"sharing a path with #2360: {len(shared)}")
    allc = sorted({path for _, paths in shared for path in paths})
    print("  their shared paths:", allc)
    newest = sorted(prs, key=lambda p: p["createdAt"])[-3:]
    for p in newest:
        print("  newest:", p["number"], p["createdAt"], p["headRefName"][:60], "draft" if p["isDraft"] else "")


if __name__ == "__main__":
    main()
