#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27B (adversarial on round 26's changes: C6 and O13, the archive record's Round 25 corrections, the gate scripts' hand archive, #2360's fetch before merge-tree, a stopped leg's .sha time, the bar's f008 step, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q07_open_prs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27B probe: list open juniper-ml PRs (number, head ref, created/updated) and their
paths by `gh api` GETs, then report (a) any PR whose paths meet the branch's paths and (b) the
PRs sharing a path with #2360. Prints no author, no email and no body text.

Usage: q07_open_prs.py <branch_paths.txt> <out_dir>
"""
import json
import subprocess
import sys
from pathlib import Path

REPO = "pcalnon/juniper-ml"
SHARED_2360 = {
    ".github/workflows/ci.yml",
    "CHANGELOG.md",
    "docs/REFERENCE.md",
    "docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md",
    "scripts/wake_the_claude.bash",
    "tests/test_wake_the_claude.py",
}


def gh_json(path):
    res = subprocess.run(["gh", "api", "--paginate", path], capture_output=True, text=True, check=True)
    text = res.stdout.strip()
    # --paginate concatenates JSON arrays as ][ ; normalise
    text = text.replace("][", ",")
    return json.loads(text) if text else []


def main():
    branch_paths = set(Path(sys.argv[1]).read_text(encoding="utf-8").split())
    out_dir = Path(sys.argv[2])
    pulls = gh_json(f"repos/{REPO}/pulls?state=open&per_page=100")
    rows = []
    by_pr = 0
    distinct = set()
    meet_branch = []
    share_2360 = []
    for pr in sorted(pulls, key=lambda p: p["number"]):
        num = pr["number"]
        files = gh_json(f"repos/{REPO}/pulls/{num}/files?per_page=100")
        names = sorted({f["filename"] for f in files} | {f.get("previous_filename") for f in files if f.get("previous_filename")})
        by_pr += len(names)
        distinct.update(names)
        rows.append({"number": num, "head": pr["head"]["ref"], "base": pr["base"]["ref"], "created": pr["created_at"], "updated": pr["updated_at"], "draft": pr["draft"], "paths": names})
        if branch_paths & set(names):
            meet_branch.append((num, sorted(branch_paths & set(names))))
        if SHARED_2360 & set(names) and num != 2360:
            share_2360.append((num, sorted(SHARED_2360 & set(names))))
    (out_dir / "q07_open_prs.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    print(f"open PRs: {len(rows)}; paths by PR: {by_pr}; distinct: {len(distinct)}")
    print(f"meeting the branch's paths: {meet_branch}")
    print(f"sharing a path with #2360 (excluding itself): {len(share_2360)}; paths: {sorted({p for _, ps in share_2360 for p in ps})}")
    branchy = [r["number"] for r in rows if r["head"] == "docs/canopy-e2e-phase16" or "phase17" in r["head"].lower() or "phase-17" in r["head"].lower()]
    print(f"PRs from docs/canopy-e2e-phase16 or naming phase 17 in the head: {branchy}")
    for r in rows:
        print(f"#{r['number']} {r['head'][:60]} created={r['created']} updated={r['updated']} draft={r['draft']} n={len(r['paths'])}")


if __name__ == "__main__":
    main()
