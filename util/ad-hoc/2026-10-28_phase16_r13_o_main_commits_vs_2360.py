# Archived 2026-10-28: Phase 16 review, round 13, The orchestrator of round 13 (its reads: which of main's commits touch #2360's files, the stack's line moves at #2360's head, and the G5 tool on the shapes of Lane 16P-R13A's MINOR 7) (lane 'o').
# Its own probe, copied from the lane's scratch path 'main_commits_vs_2360.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Which of main's commits since #2360's merge base touch #2360's files (read-only gh GETs)."""

import json
import subprocess
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


REPO = "pcalnon/juniper-ml"


def gh(path):
    out = subprocess.run(["gh", "api", path], check=True, capture_output=True, text=True).stdout
    return json.loads(out)


def main():
    pr_files = set(_p16_read(sys.argv[1]).split())
    cmp = gh(f"repos/{REPO}/compare/ff6cc37d...main")
    for c in cmp["commits"]:
        full = gh(f"repos/{REPO}/commits/{c['sha']}")
        shared = sorted(f["filename"] for f in full["files"] if f["filename"] in pr_files)
        print(c["sha"][:8], c["commit"]["committer"]["date"], " ".join(shared) or "-")


if __name__ == "__main__":
    main()
