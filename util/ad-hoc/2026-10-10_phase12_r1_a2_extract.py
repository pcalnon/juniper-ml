<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12a2.a3XwwV/bin/extract.py
# Written by Lane 12-A2 (measurement re-creation, raw-evidence-first), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Extract frozen-commit files into the scratch dir (read-only on the repo)."""
import os
import subprocess
import sys
<<<<<<< HEAD
<<<<<<< HEAD
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

W = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
=======

W = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

W = str(Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHA = "9d514232"


def show(path):
    return subprocess.run(["git", "-C", W, "show", f"{SHA}:{path}"], check=True, capture_output=True).stdout


def ls(prefix):
    out = subprocess.run(["git", "-C", W, "ls-tree", "-r", "--name-only", SHA, "--", prefix], check=True, capture_output=True, text=True).stdout
    return [x for x in out.splitlines() if x]


def main():
    dest = sys.argv[1]
    os.makedirs(dest, exist_ok=True)
    for p in sys.argv[2:]:
        if p.endswith("/"):
            for f in ls(p):
                with open(os.path.join(dest, os.path.basename(f)), "wb") as fh:
                    fh.write(show(f))
                print("wrote", os.path.basename(f))
        else:
            with open(os.path.join(dest, os.path.basename(p)), "wb") as fh:
                fh.write(show(p))
            print("wrote", os.path.basename(p))


if __name__ == "__main__":
    main()
