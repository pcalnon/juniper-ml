#!/usr/bin/env python3
<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 5 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R5B.B29F57/cadence_stats.py
# Written by Lane 12-R5B (analysis review, adversarial, on round 4's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round5.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Recompute the full-mode cadence figures, sub-second gaps and fetch counts (read-only)."""
import json
import statistics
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
for name in (
    "2026-10-10_full_mode_cadence.json",
    "2026-10-10_full_mode_cadence_demo_merge-25c5c887.json",
    "2026-10-10_full_mode_cadence_demo_parent-4f69524b.json",
):
    doc = json.loads(subprocess.run(["git", "-C", WT, "show", f"7942895d:{D}{name}"], capture_output=True, check=True).stdout)
    for leg in doc["legs"]:
        reqs = sorted(leg["requests"], key=lambda r: r["start_ms"])
        starts = [r["start_ms"] for r in reqs]
        gaps = [b - a for a, b in zip(starts, starts[1:])]
        sub = [g for g in gaps if g < 1000]
        fetch = [r for r in reqs if r.get("fetch")]
        fstarts = [r["start_ms"] for r in fetch]
        fgaps = [(b - a) / 1000 for a, b in zip(fstarts, fstarts[1:])]
        reasons = {}
        for r in reqs:
            reasons[r.get("reason")] = reasons.get(r.get("reason"), 0) + 1
        print(name, leg["label"], leg["served"]["git_sha"][:8])
        print("  n req", len(reqs), "gaps", len(gaps), "median gap", round(statistics.median(gaps), 1), "min", round(min(gaps), 1), "max", round(max(gaps), 1))
        print("  sub-second gaps:", len(sub), [round(g) for g in sub])
        print("  gaps <=1100:", sum(1 for g in gaps if g <= 1100))
        print("  predicted fetches", len(fetch), "fetch-to-fetch s median", round(statistics.median(fgaps), 2) if fgaps else None)
        print("  reasons", reasons, "recorded cycle median", leg["cycle_ms"]["median"])
