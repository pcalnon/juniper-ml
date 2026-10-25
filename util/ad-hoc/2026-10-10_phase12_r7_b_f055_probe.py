<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 7 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R7B.YMiD9P/f055_probe.py
# Written by Lane 12-R7B (analysis review, adversarial, on round 6's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round7.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Lane 12-R7B: what changed on the idle legs' status bar (F-055 census) and in the injection runs' pages."""
import json
import os
import subprocess
<<<<<<< HEAD
<<<<<<< HEAD
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

SCR = os.path.dirname(os.path.abspath(__file__))
os.environ["TMPDIR"] = SCR
WT = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
=======

SCR = os.path.dirname(os.path.abspath(__file__))
os.environ["TMPDIR"] = SCR
WT = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

SCR = os.path.dirname(os.path.abspath(__file__))
os.environ["TMPDIR"] = SCR
WT = str(Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
BASE = "reports/e2e-canopy-2026-09-02/pacer-merged-live/"
for fn in ("2026-10-10_status_bar_apply_census_merge_25c5c887.json", "2026-10-10_status_bar_apply_census_parent_4f69524b.json", "2026-10-10_failure_injection.json", "2026-10-10_failure_injection_run2_shim.json"):
    r = subprocess.run(["git", "-C", WT, "show", f"edf8984a:{BASE}{fn}"], capture_output=True)
    d = json.loads(r.stdout)
    with open(os.path.join(SCR, "ev", fn), "wb") as f:
        f.write(r.stdout)
    print("==", fn)
    if isinstance(d, dict):
        for k, v in d.items():
            s = json.dumps(v)
            print(f"  {k}: {type(v).__name__} len={len(s)} :: {s[:300]}")
