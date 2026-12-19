#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13A (replay and re-derivation of round 12's pass, records, probes, the G5 tool's ast change and p06's fix) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p20_open_prs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13A probe 20: read-only gh GETs: juniper-ml's open PRs, each one's files against the branch's 760 paths
(pr_paths_cc2_mine.txt), and any PR from docs/canopy-e2e-phase16. Prints numbers, titles and overlaps only."""

import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
branch = set((HERE / "pr_paths_cc2_mine.txt").read_text().split())
out = subprocess.run(["gh", "pr", "list", "--repo", "pcalnon/juniper-ml", "--state", "open", "--json", "number,title,headRefName", "--limit", "50"], capture_output=True, text=True)
prs = json.loads(out.stdout)
print("open PRs:", [p["number"] for p in prs])
for p in prs:
    f = subprocess.run(["gh", "pr", "view", str(p["number"]), "--repo", "pcalnon/juniper-ml", "--json", "files"], capture_output=True, text=True)
    files = {x["path"] for x in json.loads(f.stdout)["files"]}
    print(f"  #{p['number']} files {len(files)} overlap {len(files & branch)} {sorted(files & branch)[:3]} | {p['title'][:70]!r}")
h = subprocess.run(["gh", "pr", "list", "--repo", "pcalnon/juniper-ml", "--head", "docs/canopy-e2e-phase16", "--state", "all", "--json", "number"], capture_output=True, text=True)
print("PRs from docs/canopy-e2e-phase16:", h.stdout.strip())
