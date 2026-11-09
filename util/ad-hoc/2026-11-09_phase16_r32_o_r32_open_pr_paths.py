# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_open_pr_paths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""List every open juniper-ml PR's paths by ``gh api`` GETs (no shell loop over ``gh``), write them by PR and distinct,
and count how many lie among the branch's own paths (its commits since the base plus what is staged), for round 24's
record of what had happened since round 23's freeze. Run from the juniper-ml worktree root:
    python3 tmp/phase16-round32/o/r32_open_pr_paths.py <out by-PR file> <out distinct file> [base, default f694a450]
Prints each PR's number, head branch and path count, then the totals and the shared paths.
"""

import json
import subprocess  # nosec B404 - runs gh and git with fixed argv
import sys
from pathlib import Path

REPO = "pcalnon/juniper-ml"


def run(*argv):
    return subprocess.run(list(argv), capture_output=True, text=True, check=True).stdout  # nosec B603 - fixed argv, no shell


def main():
    by_pr_out, distinct_out = Path(sys.argv[1]), Path(sys.argv[2])
    base = sys.argv[3] if len(sys.argv) > 3 else "f694a450"
    prs = json.loads(run("gh", "pr", "list", "--repo", REPO, "--state", "open", "--limit", "200", "--json", "number,headRefName"))
    rows = []
    for pr in sorted(prs, key=lambda p: -p["number"]):
        files = run("gh", "api", "--paginate", f"repos/{REPO}/pulls/{pr['number']}/files", "--jq", ".[].filename").split()
        print(f"#{pr['number']} {pr['headRefName']}: {len(files)} path(s)")
        rows += [(pr["number"], f) for f in files]
    by_pr_out.write_text("".join(f"{n} {f}\n" for n, f in rows), encoding="utf-8")
    distinct = sorted({f for _n, f in rows})
    distinct_out.write_text("".join(f"{f}\n" for f in distinct), encoding="utf-8")
    mine = set(run("git", "diff", "--name-only", base, "HEAD").split()) | set(run("git", "diff", "--name-only", "--cached", "HEAD").split())
    shared = sorted(set(distinct) & mine)
    print(f"open PRs {len(prs)}; paths counted by PR {len(rows)}, distinct {len(distinct)}; branch paths {len(mine)}; shared {len(shared)}")
    for p in shared:
        print("  shared:", p)


if __name__ == "__main__":
    main()
