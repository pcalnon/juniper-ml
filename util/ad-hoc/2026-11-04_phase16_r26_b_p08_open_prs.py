#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26B (adversarial on round 25's changes: O13's ruling, a restarted leg's start and copy, the restart recipe, the classes and their greps, #2360's step, item 35, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p08_open_prs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R26B probe p08: the open juniper-ml PRs' paths by REST GETs, against the branch's paths and #2360's.

Writes open_pr_paths_bypr.txt (number<TAB>path) beside this script and prints the counts: open PRs, paths by PR,
distinct paths, those among the branch's (branch_paths.txt) and those shared with #2360's files (pr2360_paths.txt,
which this script also writes from GitHub). Prints PR numbers, creation times and paths only."""
import json
import subprocess
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
SLUG = "pcalnon/juniper-ml"


def gh_json(path):
    out = subprocess.run(["gh", "api", "--paginate", path], capture_output=True, text=True, check=True).stdout
    # --paginate concatenates JSON arrays as "][": normalise
    out = out.replace("][", ",")
    return json.loads(out)


def main():
    prs = gh_json(f"repos/{SLUG}/pulls?state=open&per_page=100")
    rows = []
    created = {}
    for pr in prs:
        n = pr["number"]
        created[n] = pr["created_at"]
        files = gh_json(f"repos/{SLUG}/pulls/{n}/files?per_page=100")
        for f in files:
            rows.append((n, f["filename"]))
    (D / "open_pr_paths_bypr.txt").write_text("".join(f"{n}\t{p}\n" for n, p in sorted(rows)), encoding="utf-8")
    f2360 = gh_json(f"repos/{SLUG}/pulls/2360/files?per_page=100")
    p2360 = sorted({f["filename"] for f in f2360})
    (D / "pr2360_paths.txt").write_text("".join(p + "\n" for p in p2360), encoding="utf-8")
    branch = {ln.strip() for ln in (D / "branch_paths.txt").read_text(encoding="utf-8").splitlines() if ln.strip()}
    distinct = {p for _, p in rows}
    print(f"open PRs {len(prs)}; paths by PR {len(rows)}; distinct {len(distinct)}; among the branch's {len(distinct & branch)}")
    share = sorted({n for n, p in rows if p in set(p2360) and n != 2360})
    shared_paths = sorted({p for n, p in rows if p in set(p2360) and n != 2360})
    print(f"#2360 files {len(p2360)}; open PRs sharing a path with it: {len(share)}; paths {shared_paths}")
    newest = sorted(created.items(), key=lambda kv: kv[1])[-5:]
    print("newest five open PRs:", newest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
