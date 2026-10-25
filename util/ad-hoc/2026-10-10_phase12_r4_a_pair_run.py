<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 4 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R4A.B86lgL/bin/pair_run.py
# Written by Lane 12-R4A (measurement re-creation, on round 3's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round4.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Run each CodeQL-edited r3 probe, verbatim and fixed, on the same evidence inputs; compare stdout, stderr, exit.

usage: python3 -B pair_run.py
"""
import os
import subprocess
import sys
from pathlib import Path

S = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad/lane12R4A.B86lgL")
<<<<<<< HEAD
<<<<<<< HEAD
W = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
=======
W = Path("/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke")
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
W = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
E = W / "reports/e2e-canopy-2026-09-02/pacer-merged-live"
VERB = S / "verbatim"
FIX = S / "rebuild/util/ad-hoc"
env = dict(os.environ, TMPDIR=str(S), PYTHONDONTWRITEBYTECODE="1")
inj = [str(E / "2026-10-10_failure_injection.json"), str(E / "2026-10-10_failure_injection_run2_shim.json")]
demo = [str(E / "2026-10-10_full_mode_cadence_demo_merge-25c5c887.json"), str(E / "2026-10-10_full_mode_cadence_demo_parent-4f69524b.json")]
cen = str(E / "f058-census-demo-training-merge-25c5c887.json")
CASES = {
    "r3_a_cadence_periods.py": demo,
    "r3_a_census_peek.py": [cen],
    "r3_a_handler_gate.py": demo,
    "r3_a_inflight.py": [cen, "168700", "288700"],
    "r3_a_inj_dump.py": [inj[0]],
    "r3_a_inj_summary.py": inj,
    "r3_a_req_window.py": [cen, "650000", "730000"],
    "r3_a_shape.py": [inj[0]],
    "r3_b_inj.py": inj,
    "r3_b_periods.py": demo,
}
for suffix, args in CASES.items():
    name = f"2026-10-10_phase12_{suffix}"
    outs = []
    for d in (VERB, FIX):
        p = subprocess.run([sys.executable, "-B", "-I", str(d / name), *args], cwd=str(S), capture_output=True, text=True, env=env, timeout=600)
        outs.append((p.returncode, p.stdout, p.stderr))
    same = outs[0] == outs[1]
    print(f"{suffix:28s} exit {outs[0][0]}/{outs[1][0]} stdout {len(outs[0][1])}B stderr {len(outs[0][2])}B identical={same}")
    if outs[0][2].strip():
        print("   stderr tail:", outs[0][2].strip()[-200:])
