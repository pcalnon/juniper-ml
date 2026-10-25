<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 9 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R9B.Bc7AbP/bin/inj.py
# Written by Lane 12-R9B (analysis review, adversarial, on round 8's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round9.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Read the failure-injection run 1 JSON (git blob) and print each injection's leg, lane, kind and gap."""
import json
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
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = "reports/e2e-canopy-2026-09-02/pacer-merged-live/2026-10-10_failure_injection.json"
raw = subprocess.run(["git", "-C", WT, "show", "2c7fdd57:" + P], capture_output=True, check=True).stdout
d = json.loads(raw)
print("top keys", list(d.keys())[:20])


def walk(o, path=""):
    if isinstance(o, dict):
        keys = set(o.keys())
        if {"kind"} & keys or {"failure"} & keys:
            print(path, {k: o[k] for k in o if not isinstance(o[k], (dict, list))})
        for k, v in o.items():
            walk(v, path + "/" + str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk(v, path + "[%d]" % i)


walk(d)
