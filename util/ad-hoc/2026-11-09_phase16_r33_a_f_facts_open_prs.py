# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/open_prs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Open juniper-ml PRs' paths by ``gh`` GETs, and those shared with #2360 and with the branch (Lane 16P-R33A facts fork).

Usage: python3 -B open_prs.py <branch paths file> <out by-PR file>
Prints the time, the open PRs' count, paths counted by PR and distinct, the branch overlap, #2360's path count, the
PRs (other than #2360) sharing a path with it and the shared paths. Writes "N path" lines to <out by-PR file>.
"""

import json
import subprocess  # nosec B404 - runs gh with fixed argv (GETs only)
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = "pcalnon/juniper-ml"


def run(*argv):
    return subprocess.run(list(argv), capture_output=True, text=True, check=True).stdout  # nosec B603 - fixed argv, no shell


def files_of(n):
    return run("gh", "api", "--paginate", f"repos/{REPO}/pulls/{n}/files?per_page=100", "--jq", ".[].filename").split()


def main():
    branch = {ln.strip() for ln in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if ln.strip()}
    out = Path(sys.argv[2])
    print("time", datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    prs = json.loads(run("gh", "pr", "list", "--repo", REPO, "--state", "open", "--limit", "300", "--json", "number,createdAt"))
    rows = []
    by = {}
    for pr in sorted(prs, key=lambda p: p["number"]):
        fs = files_of(pr["number"])
        by[pr["number"]] = set(fs)
        rows += [(pr["number"], f) for f in fs]
    out.write_text("".join(f"{n} {f}\n" for n, f in rows), encoding="utf-8")
    distinct = {f for _n, f in rows}
    print(f"open PRs {len(prs)}: {sorted(by)}")
    print(f"paths counted by PR {len(rows)}, distinct {len(distinct)}, shared with the branch {len(distinct & branch)}")
    f2360 = by.get(2360) or set(files_of(2360))
    print(f"#2360 paths: {len(f2360)}; open: {2360 in by}")
    sharing = {n: sorted(fs & f2360) for n, fs in by.items() if n != 2360 and fs & f2360}
    via = sorted(set().union(*sharing.values())) if sharing else []
    print(f"PRs sharing a path with #2360: {len(sharing)}; through {len(via)} of its paths: {via}")
    print("  .pre-commit-config.yaml in #2360's paths:", ".pre-commit-config.yaml" in f2360, "; among shared:", ".pre-commit-config.yaml" in via)
    print("  sharing PRs:", sorted(sharing))


if __name__ == "__main__":
    main()
