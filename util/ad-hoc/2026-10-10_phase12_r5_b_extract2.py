#!/usr/bin/env python3
<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 5 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R5B.B29F57/extract2.py
# Written by Lane 12-R5B (analysis review, adversarial, on round 4's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round5.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Extract the ledger at earlier freezes, and round reports, into scratch (read-only)."""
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
S = os.path.dirname(os.path.abspath(__file__))
L = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
PAIRS = [
    ("3a929ce9", L, "ledger_r2.md"),
    ("4dc1c917", L, "ledger_r1.md"),
    ("9d514232", L, "ledger_r0.md"),
    ("7942895d", "reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round3.md", "reports_r3.md"),
    ("7942895d", "reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round2.md", "reports_r2.md"),
    ("7942895d", "notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-FRONTEND-VALIDATION-PLAN.md", "plan.md"),
]
for sha, path, name in PAIRS:
    r = subprocess.run(["git", "-C", WT, "show", f"{sha}:{path}"], capture_output=True)
    if r.returncode != 0:
        print("FAIL", sha, path, r.stderr.decode()[:200])
        continue
    with open(os.path.join(S, name), "wb") as fh:
        fh.write(r.stdout)
    print("ok", name, len(r.stdout))
