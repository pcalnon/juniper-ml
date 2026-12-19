#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26B (adversarial on round 25's changes: O13's ruling, a restarted leg's start and copy, the restart recipe, the classes and their greps, #2360's step, item 35, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p11_merge_times.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; dropped import(s): json (from `import json`).
"""Lane 16P-R26B probe p11: GitHub's merge time, merge commit and file count of PRs, by REST GETs.
Prints number, state, merged_at, merge commit (8) and changed_files; never an email address."""
import subprocess
import sys

PRS = [
    ("juniper-ml", 2399), ("juniper-ml", 2400), ("juniper-ml", 2401), ("juniper-ml", 2408), ("juniper-ml", 2411),
    ("juniper-ml", 2405), ("juniper-ml", 2423), ("juniper-ml", 2415), ("juniper-ml", 2438), ("juniper-ml", 2402),
    ("juniper-ml", 2396), ("juniper-cascor", 723), ("juniper-data", 508), ("juniper-canopy", 788),
    ("juniper-canopy", 786),
]


def main():
    for repo, n in PRS:
        out = subprocess.run(
            ["gh", "api", f"repos/pcalnon/{repo}/pulls/{n}", "--jq",
             "{state, merged_at, created_at, mc: (.merge_commit_sha // \"\")[0:8], files: .changed_files}"],
            capture_output=True, text=True, check=False,
        )
        print(f"{repo}#{n}: {out.stdout.strip() or out.stderr.strip()[:120]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
