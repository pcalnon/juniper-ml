#!/usr/bin/env python3
<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 5 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R5B.B29F57/peek_cadence.py
# Written by Lane 12-R5B (analysis review, adversarial, on round 4's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round5.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Peek at the full-mode cadence transcripts' structure (read-only, via git show)."""
import json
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
D = "reports/e2e-canopy-2026-09-02/pacer-merged-live/"
for name in ("2026-10-10_full_mode_cadence.json", "2026-10-10_full_mode_cadence_demo_merge-25c5c887.json"):
    raw = subprocess.run(["git", "-C", WT, "show", f"7942895d:{D}{name}"], capture_output=True, check=True).stdout
    doc = json.loads(raw)

    def walk(o, path="", depth=0):
        if depth > 4:
            return
        if isinstance(o, dict):
            for k, v in list(o.items())[:40]:
                t = type(v).__name__
                extra = f" len={len(v)}" if isinstance(v, (list, dict, str)) else f" = {v!r}"[:80]
                print("  " * depth + f"{path}.{k}: {t}{extra}")
                if isinstance(v, (dict, list)):
                    walk(v, f"{path}.{k}", depth + 1)
        elif isinstance(o, list) and o:
            print("  " * depth + f"{path}[0]: {type(o[0]).__name__}")
            walk(o[0], f"{path}[0]", depth + 1)

    print("=====", name)
    walk(doc)
