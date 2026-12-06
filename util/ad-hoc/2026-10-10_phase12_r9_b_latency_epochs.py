# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 9 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R9B.Bc7AbP/bin/latency_epochs.py
# Written by Lane 12-R9B (analysis review, adversarial, on round 8's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round9.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""From the latency drive JSON: per leg, the allow window's epoch span and duration, the deny window's samples."""
import json
import os

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(S, "latency_drive.json")) as fh:
    d = json.load(fh)
print("args", d["args"])
for leg in d["legs"]:
    a = leg["allow_samples"]
    ep = [s["epoch"] for s in a]
    t = [s["t_s"] for s in a]
    print(leg["label"], leg["served"]["git_sha"][:8], "allow n", len(a), "t", t[0], t[-1], "dt", round(t[-1] - t[0], 2),
          "epoch", ep[0], ep[-1], "d", ep[-1] - ep[0], "rate", round((ep[-1] - ep[0]) / (t[-1] - t[0]), 3))
    phases = {}
    for s in a:
        phases[s["phase"]] = phases.get(s["phase"], 0) + 1
    print("  phases", phases)
    # epoch increments between successive samples, by phase
    incs = []
    for i in range(1, len(a)):
        incs.append((round(a[i]["t_s"] - a[i - 1]["t_s"], 2), a[i]["epoch"] - a[i - 1]["epoch"], a[i]["phase"]))
    print("  incs first 20", incs[:20])
    print("  monotone?", all(x[1] >= 0 for x in incs))
    dn = leg["deny_samples"]
    print("  deny n", len(dn), "first", {k: dn[0][k] for k in ("t_s", "status_text", "is_running", "phase", "epoch")}, "last", {k: dn[-1][k] for k in ("t_s", "status_text", "is_running", "phase", "epoch")})
    print("  verdicts", leg["verdicts"])
    print("  rtt", leg["round_trip_ms"])
    print("  stop", leg["stop"])
