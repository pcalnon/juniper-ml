# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 2 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12r2b.loIQUO/run_trace.py
# Written by Lane 12-R2B (analysis review, adversarial, on round 1's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round2.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Run the pass's release trace (report and --self-test) and the alias replay on every census v2 transcript (copies in scratch)."""
import subprocess, sys, os, re
S = os.path.dirname(os.path.abspath(__file__))
T = os.path.join(S, "tree_4dc1c917")
AD = os.path.join(T, "util", "ad-hoc")
TRACE = os.path.join(AD, "2026-10-05_f058_census_v2_release_trace.py")
REPLAY = os.path.join(AD, "2026-10-05_f058_watchdog_alias_replay.py")
R = os.path.join(T, "reports", "e2e-canopy-2026-09-02")
files = [
    "f058-census-v2/2026-10-05_census_live.json",
    "f058-census-v2/run2/2026-10-05_census_live.json",
    "pacer-live/f058-census-run1.json",
    "pacer-live/f058-census-run2.json",
    "pacer-live/f058-census-run3-v2.json",
    "pacer-live/f058-census-run4-final.json",
    "pacer-merged-live/f058-census-25c5c887-run1.json",
    "pacer-merged-live/f058-census-25c5c887-run2.json",
    "pacer-merged-live/f058-census-4f69524b-control.json",
    "pacer-merged-live/f058-census-demo-training-merge-25c5c887.json",
    "pacer-merged-live/f058-census-demo-training-parent-4f69524b.json",
]
env = dict(os.environ)
env["TMPDIR"] = S
mode = sys.argv[1] if len(sys.argv) > 1 else "report"
for f in files:
    p = os.path.join(R, f)
    if mode == "report":
        r = subprocess.run([sys.executable, "-B", "-I", TRACE, p], capture_output=True, text=True, cwd=S, env=env)
    elif mode == "selftest":
        r = subprocess.run([sys.executable, "-B", "-I", TRACE, p, "--self-test"], capture_output=True, text=True, cwd=S, env=env)
    elif mode == "replay":
        r = subprocess.run([sys.executable, "-B", "-I", REPLAY, p], capture_output=True, text=True, cwd=S, env=env)
    print("=" * 20, f, "exit", r.returncode)
    out = r.stdout + r.stderr
    if mode == "report":
        for line in out.splitlines():
            if re.search(r"push-order|PUSH-ORDER|alternation|releases|episodes|fires|evict|Traceback|Error", line, re.I):
                print("  ", line[:400])
    else:
        print("\n".join("   " + l[:400] for l in out.splitlines()[-40:]))
