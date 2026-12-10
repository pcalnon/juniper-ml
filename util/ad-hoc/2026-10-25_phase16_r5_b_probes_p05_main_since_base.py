# Archived 2026-10-25: Phase 16 review, round 5, Lane 16P-R5B (adversarial on round 4's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p05_main_since_base.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R5B p05: summarise the GitHub compare of f694a450...main (commits, files), intersect its files with the
branch's paths, and flag any main path that states this arc's numbers (the ledger, the parent, the INDEX, h1021, any
canopy-e2e or handoff path). Prints commit subjects only: no author lines.

Usage: python3 -I p05_main_since_base.py <lane_dir>
"""
import json
import sys
from pathlib import Path

d = Path(sys.argv[1])
cmp_ = json.loads((d / "gh_compare_main.json").read_text())
print("status:", cmp_.get("status"), "ahead_by:", cmp_.get("ahead_by"), "behind_by:", cmp_.get("behind_by"), "total_commits:", cmp_.get("total_commits"))
commits = cmp_.get("commits", [])
for c in commits:
    msg = c["commit"]["message"].splitlines()[0]
    when = c["commit"]["committer"]["date"]
    print(" ", c["sha"][:8], when, msg[:150])
files = [f["filename"] for f in cmp_.get("files", [])]
print("files:", len(files))
branch = set(ln.split("\t")[1] for ln in (d / "branch_name_status.txt").read_text().splitlines() if ln)
shared = sorted(set(files) & branch)
print("shared with branch:", len(shared), shared)
arc = [f for f in files if any(k in f for k in ("canopy", "HANDOFF_2026-10-03", "INDEX", "e2e", "E2E", "ledger"))]
print("arc-looking paths on main:", arc)
if commits:
    print("main head:", commits[-1]["sha"])
