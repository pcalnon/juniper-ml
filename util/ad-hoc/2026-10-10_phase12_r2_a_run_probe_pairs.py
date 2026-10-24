# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 2 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R2A.LFK2b7/bin/run_probe_pairs.py
# Written by Lane 12-R2A (measurement re-creation, on round 1's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round2.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Run each archived probe twice on the same input -- the reconstructed pre-CodeQL copy and the frozen (edited) copy --
and compare exit status, stdout and stderr. Paths are absolute; the cwd is an empty scratch dir.

usage: python3 -B run_probe_pairs.py <scratch root>
"""
import subprocess
import sys
from pathlib import Path

S = Path(sys.argv[1]).resolve()
PRE = S / "pre_edit"
POST = S / "t4/util/ad-hoc"
EV = S / "t4/reports/e2e-canopy-2026-09-02/pacer-merged-live"
CEN = S / "t4/reports/e2e-canopy-2026-09-02/f058-census-v2"
LEDGER9 = S / "t9/notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
A3OUT = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad/lane12A3.NUjtl1/out")
CWD = S / "probe_cwd"
CWD.mkdir(exist_ok=True)
P = "2026-10-10_phase12_r1_"
CASES = [
    ("a1_pacer_hash.py", [S / "dm_25c5c887.py", "30000"]),
    ("a2_allow_reader.py", [EV / "2026-10-10_allow_arm_latency_drive.json"]),
    ("a2_cadence_reader.py", [EV / "2026-10-10_full_mode_cadence.json"]),
    ("a2_census_reader.py", [EV / "f058-census-4f69524b-control.json", EV / "f058-census-demo-training-parent-4f69524b.json", EV / "f058-census-25c5c887-run2.json"]),
    ("a2_deps_diff.py", [EV / "2026-10-10_leg8052_dash_dependencies_25c5c887.json", EV / "2026-10-10_leg8053_dash_dependencies_4f69524b.json"]),
    ("a2_dump_range.py", [EV / "f058-census-demo-training-parent-4f69524b.json", "250", "256"]),
    ("a2_inj_early.py", [EV / "2026-10-10_failure_injection.json", "pacer"]),
    ("a2_inj_reader.py", [EV / "2026-10-10_failure_injection.json", EV / "2026-10-10_failure_injection_run2_shim.json"]),
    ("a2_release_gap.py", [EV / "f058-census-demo-training-parent-4f69524b.json"]),
    ("a3_aa_dump.py", [EV / "2026-10-10_allow_arm_latency_drive.json"]),
    ("a3_at_check.py", [EV / "f058-census-demo-training-parent-4f69524b.json", EV / "f058-census-demo-training-merge-25c5c887.json"]),
    ("a3_classify_all.py", [S / "t4/util/ad-hoc", EV / "2026-10-10_leg8052_dash_dependencies_25c5c887.json", EV / "2026-10-10_leg8053_dash_dependencies_4f69524b.json"]),
    ("a3_cs_names.py", [EV / "2026-10-10_leg8052_dash_dependencies_25c5c887.json", EV / "2026-10-10_leg8053_dash_dependencies_4f69524b.json"]),
    ("a3_deps_feeders.py", [EV]),
    ("a3_fi_dump.py", [EV / "2026-10-10_failure_injection_run2_shim.json"]),
    ("a3_fi_gaps.py", [EV / "2026-10-10_failure_injection.json"]),
    ("a3_fi_live_check.py", [A3OUT / "fi_live.json"]),
    ("a3_fi_live_timeline.py", [A3OUT / "fi_live.json"]),
    ("a3_fm_dump.py", [EV / "2026-10-10_full_mode_cadence.json"]),
    ("a3_full_diff.py", [EV / "2026-10-10_leg8052_dash_dependencies_25c5c887.json", EV / "2026-10-10_leg8053_dash_dependencies_4f69524b.json"]),
    ("a3_lane_dump.py", [EV / "f058-census-25c5c887-run1.json"]),
    ("a3_linerefs.py", [S / "canopy25c"]),
    ("b1_status_limits.py", [LEDGER9]),
    ("b2_push_walk.py", [EV / "f058-census-demo-training-parent-4f69524b.json", CEN / "2026-10-05_census_live.json"]),
    ("b2_scan_mentions.py", [LEDGER9]),
]
n_same = 0
for name, args in CASES:
    res = []
    for d in (PRE, POST):
        r = subprocess.run([sys.executable, "-B", str(d / (P + name)), *map(str, args)], capture_output=True, text=True, cwd=str(CWD), timeout=600)
        res.append((r.returncode, r.stdout, r.stderr.replace(str(d), "<DIR>")))
    same = res[0] == res[1]
    n_same += same
    print(f"{name:28s} pre exit {res[0][0]} post exit {res[1][0]}; stdout {len(res[0][1])} chars; identical {same}" + ("" if res[0][0] == 0 else f"  [stderr tail: {res[0][2].strip().splitlines()[-1][:120] if res[0][2].strip() else ''}]"))
    if not same:
        print("   PRE stdout tail:", res[0][1][-300:], "\n   POST stdout tail:", res[1][1][-300:], "\n   PRE err:", res[0][2][-300:], "\n   POST err:", res[1][2][-300:])
print(f"{n_same} of {len(CASES)} identical")
