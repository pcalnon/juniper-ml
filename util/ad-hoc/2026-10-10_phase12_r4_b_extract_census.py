<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 4 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, /tmp/tmp.ejIeInSlRr/extract_census.py
# Written by Lane 12-R4B (analysis review, adversarial, on round 3's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round4.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Extract the eleven census v2 transcripts at 5996ef22 into scratch (read-only git show from the worktree)."""
import os
import subprocess
<<<<<<< HEAD
<<<<<<< HEAD
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

WT = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
=======

WT = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

WT = str(Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
OUT = "/tmp/tmp.ejIeInSlRr/census"
BASE = "reports/e2e-canopy-2026-09-02/"
FILES = [
    "f058-census-v2/2026-10-05_census_live.json",
    "f058-census-v2/run2/2026-10-05_census_live.json",
    "pacer-live/f058-census-run1.json",
    "pacer-live/f058-census-run2.json",
    "pacer-live/f058-census-run3-v2.json",
    "pacer-live/f058-census-run4-final.json",
    "pacer-merged-live/f058-census-25c5c887-run1.json",
    "pacer-merged-live/f058-census-25c5c887-run2.json",
    "pacer-merged-live/f058-census-4f69524b-control.json",
    "pacer-merged-live/f058-census-demo-training-merge-25c5c887.json",
    "pacer-merged-live/f058-census-demo-training-parent-4f69524b.json",
]
os.makedirs(OUT, exist_ok=True)
for f in FILES:
    r = subprocess.run(["git", "-C", WT, "show", f"5996ef22:{BASE}{f}"], capture_output=True)
    name = f.replace("/", "__")
    with open(os.path.join(OUT, name), "wb") as fh:
        fh.write(r.stdout)
    print(r.returncode, len(r.stdout), name)
