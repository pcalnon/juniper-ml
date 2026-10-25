#!/usr/bin/env python3
<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 5 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R5B.B29F57/triage_run.py
# Written by Lane 12-R5B (analysis review, adversarial, on round 4's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round5.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Run the repo's finding triage on the r3 and r4 ledgers copied into scratch (read-only)."""
import os
import subprocess
import sys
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
tool = os.path.join(S, "e2e_finding_triage.py")
with open(tool, "wb") as fh:
    fh.write(subprocess.run(["git", "-C", WT, "show", "7942895d:util/ad-hoc/e2e_finding_triage.py"], capture_output=True, check=True).stdout)
env = dict(os.environ)
env["TMPDIR"] = S
for name in ("ledger_r3.md", "ledger_r4.md"):
    r = subprocess.run([sys.executable, "-B", tool, "--note", os.path.join(S, name), "--open-only"], capture_output=True, text=True, env=env, cwd=S)
    print("=====", name)
    print(r.stdout)
    print(r.stderr[:300])
