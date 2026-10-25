#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4B (adversarial on round 3's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p13_changed_by_session.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4B probe 13: does HANDOFF_2026-10-25's "Changed by this session" cover every path of
`git diff --name-only f694a450 45f3281f`, with the counts it states?

Each branch path is assigned to the first of the handoff's bullets that covers it (the bullets are encoded below as
predicates, quoting the handoff's words). Prints each bullet's count against the handoff's stated count, and every
path no bullet covers.
"""
import re
import sys
from pathlib import Path

D = Path(sys.argv[1])
paths = sorted((D / "branch_names.txt").read_text(encoding="utf-8").split())
H = "prompts/thread-handoff_automated-prompts/"
INSTR = {"2026-10-10_dash_dependencies_diff.py", "2026-10-10_pacer_allow_arm_latency_drive.py", "2026-10-10_pacer_census_totals.py",
         "2026-10-10_pacer_demo_full_mode_cadence_pair.bash", "2026-10-10_pacer_demo_training_census_pair.bash",
         "2026-10-10_pacer_failure_injection.py", "2026-10-10_pacer_full_mode_cadence.py", "2026-10-10_pacer_instruments_selftest.py",
         "2026-10-10_pacer_merged_census_run.bash", "2026-10-10_pacer_merged_f055_census_pair.bash", "2026-10-10_parent_census_control_run.bash",
         "2026-10-10_run_in_canopy_env.bash", "2026-10-10_ws_liveness_probe.py"}
TOOLS = {"2026-10-10_archive_phase12_lane_probes.py", "2026-10-10_phase12_probes_codeql_fixes.py", "2026-10-10_phase12_round1_claim_checks.py",
         "2026-10-10_push_order_repair_known_answers.py"}
REPAIRS = {"2026-10-04_f058_census_v2_live.py", "2026-10-04_f058_census_v2_shim.py", "2026-10-05_f058_census_v2_release_trace.py",
           "2026-10-05_f058_watchdog_alias_replay.py"}
NEW16 = {"2026-10-23_phase16_canopy_line_relocator.py", "2026-10-24_phase16_home_path_literal_rewrite.py",
         "2026-10-24_archive_phase16_lane_probes.py", "2026-10-24_phase16_probes_codeql_fixes.py"}
bullets = [
    ("the ledger", None, lambda p: p == "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"),
    ("handoffs (6 named)", 6, lambda p: p.startswith(H)),
    ("pacer-merged-live/ (38 files)", 38, lambda p: p.startswith("reports/e2e-canopy-2026-09-02/pacer-merged-live/")),
    ("phase16-port/ (new)", None, lambda p: p.startswith("reports/e2e-canopy-2026-09-02/phase16-port/")),
    ("drafts: 2026-10-10 briefs (25)", 25, lambda p: re.match(r"reports/e2e-canopy-2026-09-02/drafts/lane12", p)),
    ("drafts: the PR body draft", 1, lambda p: p == "reports/e2e-canopy-2026-09-02/drafts/phase12_pr_body_draft.md"),
    ("drafts: lane16P* briefs", None, lambda p: re.match(r"reports/e2e-canopy-2026-09-02/drafts/lane16P", p)),
    ("consensus: 2026-10-10 rounds' reports", 10, lambda p: re.match(r"reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round\d+\.md", p)),
    ("consensus: Phase 16's", None, lambda p: re.match(r"reports/e2e-canopy-2026-09-02/consensus/2026-10-2[45]_validator_reports_phase16_port_round\d\.md", p)),
    ("2026-10-10 instruments and run wrappers (13)", 13, lambda p: Path(p).name in INSTR),
    ("2026-10-10 passes (10)", 10, lambda p: re.match(r"util/ad-hoc/2026-10-10_phase12_ledger_round\d+_corrections\.py", p)),
    ("2026-10-10 lane probes (182)", 182, lambda p: re.match(r"util/ad-hoc/2026-10-10_phase12_r\d", p)),
    ("2026-10-10 review tools (4)", 4, lambda p: Path(p).name in TOOLS),
    ("repairs (4 named)", 4, lambda p: Path(p).name in REPAIRS),
    ("new: relocator, rewrite, archiver, fixer", 4, lambda p: Path(p).name in NEW16),
    ("new: Phase 16's round passes", None, lambda p: re.match(r"util/ad-hoc/2026-10-25_phase16_ledger_round\d_corrections\.py", p)),
    ("new: its rounds' archived probes", None, lambda p: re.match(r"util/ad-hoc/2026-10-2[45]_phase16_r[123]_", p)),
]
counts = {b[0]: 0 for b in bullets}
uncovered = []
for p in paths:
    for name, _n, pred in bullets:
        if pred(p):
            counts[name] += 1
            break
    else:
        uncovered.append(p)
for name, n, _p in bullets:
    flag = "" if n is None or n == counts[name] else f"   <-- handoff says {n}"
    print(f"{counts[name]:4d}  {name}{flag}")
print("total", len(paths), "covered", len(paths) - len(uncovered))
print("UNCOVERED:", uncovered)
