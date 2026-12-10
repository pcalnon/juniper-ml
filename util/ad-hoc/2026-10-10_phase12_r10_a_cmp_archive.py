# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 10 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R10A.q2NCDN/src/cmp_archive.py
# Written by Lane 12-R10A (measurement re-creation, on round 9's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round10.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Lane 12-R10A: compare rebuilt round-9 probes with the committed ones at a revision, via `git show` from cwd (the worktree).

Usage (cwd = the worktree): python3 -B cmp_archive.py <rev> <rebuilt-dir>
Lists every committed util/ad-hoc/2026-10-10_phase12_r9_*.py at <rev>, and every rebuilt file, and reports byte equality.
"""

import subprocess
import sys
from pathlib import Path


def main():
    rev, rebuilt = sys.argv[1], Path(sys.argv[2])
    names = subprocess.run(["git", "ls-tree", "--name-only", rev, "util/ad-hoc/"], capture_output=True, text=True, check=True).stdout.split()
    committed = sorted(n.rsplit("/", 1)[-1] for n in names if n.rsplit("/", 1)[-1].startswith("2026-10-10_phase12_r9_"))
    local = sorted(p.name for p in rebuilt.glob("2026-10-10_phase12_r9_*"))
    print("committed:", len(committed), "rebuilt:", len(local))
    print("only committed:", sorted(set(committed) - set(local)))
    print("only rebuilt:", sorted(set(local) - set(committed)))
    same = 0
    for n in sorted(set(committed) & set(local)):
        blob = subprocess.run(["git", "show", f"{rev}:util/ad-hoc/{n}"], capture_output=True, check=True).stdout
        eq = blob == (rebuilt / n).read_bytes()
        same += eq
        if not eq:
            print("DIFFERS:", n)
    print(f"identical: {same} of {len(set(committed) & set(local))}")


if __name__ == "__main__":
    main()
