#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3B (adversarial on round 2's changes, the handoff chain and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p09_changed_by_session.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R3B: map every path in `git diff --name-only f694a450 5b6fdb57` onto the categories of the new
handoff's "Changed by this session", and report paths no category covers and counts a category states."""
import re
from collections import defaultdict
from pathlib import Path

OUT = Path(__file__).resolve().parent / "out"
paths = (OUT / "names_f694_5b6f.txt").read_text().split()
status = dict(ln.split("\t", 1)[::-1] for ln in (OUT / "ns_f694_5b6f.txt").read_text().splitlines())
H = "prompts/thread-handoff_automated-prompts/"
R = "reports/e2e-canopy-2026-09-02/"
U = "util/ad-hoc/"
INSTR13 = {
    "2026-10-10_dash_dependencies_diff.py", "2026-10-10_pacer_allow_arm_latency_drive.py", "2026-10-10_pacer_census_totals.py",
    "2026-10-10_pacer_demo_full_mode_cadence_pair.bash", "2026-10-10_pacer_demo_training_census_pair.bash",
    "2026-10-10_pacer_failure_injection.py", "2026-10-10_pacer_full_mode_cadence.py", "2026-10-10_pacer_instruments_selftest.py",
    "2026-10-10_pacer_merged_census_run.bash", "2026-10-10_pacer_merged_f055_census_pair.bash",
    "2026-10-10_parent_census_control_run.bash", "2026-10-10_run_in_canopy_env.bash", "2026-10-10_ws_liveness_probe.py",
}
REVIEW4 = {"2026-10-10_archive_phase12_lane_probes.py", "2026-10-10_phase12_probes_codeql_fixes.py",
           "2026-10-10_phase12_round1_claim_checks.py", "2026-10-10_push_order_repair_known_answers.py"}
REPAIRS = {"2026-10-04_f058_census_v2_live.py", "2026-10-04_f058_census_v2_shim.py",
           "2026-10-05_f058_census_v2_release_trace.py", "2026-10-05_f058_watchdog_alias_replay.py"}
NEW_TOOLS = {"2026-10-23_phase16_canopy_line_relocator.py", "2026-10-24_phase16_home_path_literal_rewrite.py",
             "2026-10-24_archive_phase16_lane_probes.py", "2026-10-24_phase16_probes_codeql_fixes.py"}
cats = defaultdict(list)
for p in paths:
    name = p.rsplit("/", 1)[-1]
    if p == "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md":
        c = "ledger"
    elif p.startswith(H):
        c = "handoff: " + name
    elif p.startswith(R + "pacer-merged-live/"):
        c = "pacer-merged-live/"
    elif p.startswith(R + "phase16-port/"):
        c = "phase16-port/"
    elif p.startswith(R + "drafts/lane12"):
        c = "drafts: 2026-10-10 briefs"
    elif p == R + "drafts/phase12_pr_body_draft.md":
        c = "drafts: PR body draft"
    elif p.startswith(R + "drafts/lane16P"):
        c = "drafts: lane16P* briefs"
    elif p.startswith(R + "consensus/2026-10-10_"):
        c = "consensus: 2026-10-10 reports"
    elif p.startswith(R + "consensus/2026-10-2"):
        c = "consensus: Phase 16 reports"
    elif p.startswith(U):
        if name in INSTR13:
            c = "util: 2026-10-10 instruments and run wrappers"
        elif re.match(r"2026-10-10_phase12_ledger_round\d+_corrections\.py$", name):
            c = "util: 2026-10-10 passes"
        elif re.match(r"2026-10-10_phase12_r[0-9][^_]*_.*\.py$", name):
            c = "util: 2026-10-10 lane probes"
        elif name in REVIEW4:
            c = "util: 2026-10-10 review tools"
        elif name in REPAIRS:
            c = "util: repairs"
        elif name in NEW_TOOLS:
            c = "util: new Phase 16 tools"
        elif re.match(r"2026-10-25_phase16_ledger_round\d+_corrections\.py$", name):
            c = "util: Phase 16 round passes"
        elif re.match(r"2026-10-24_phase16_r\d+_.*\.py$", name):
            c = "util: Phase 16 rounds' probes"
        else:
            c = "UNCOVERED"
    else:
        c = "UNCOVERED"
    cats[c].append(p)
for c in sorted(cats):
    sts = sorted({status.get(p, "?") for p in cats[c]})
    print(f"{len(cats[c]):4d}  {c}  {sts}")
    if c.startswith("UNCOVERED") or c.startswith("handoff"):
        for p in cats[c]:
            print("        ", status.get(p, "?"), p)
print("total", len(paths))
g5 = [p for p in cats["util: 2026-10-10 lane probes"] if status.get(p) == "A"]
print("2026-10-10 lane probes added:", len(g5))
