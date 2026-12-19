# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 3 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R3A.LICwzA/bin/handler_gate.py
# Written by Lane 12-R3A (measurement re-creation, on round 2's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round3.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Apply canopy's own full-mode handler gate (merge 25c5c887:8059-8064,8113; parent 4f69524b:4772,7945) to each
request of a demo-leg cadence transcript and compare with the probe's saved `fetch` flag."""
import json
import sys

LANE = "metrics-store-interval"
MOD = 5

def merge_gate(r):
    reason = r.get("reason")
    if reason in ("tick", "stale"):
        trig = LANE + ".n_intervals"
    elif reason == "extra":
        trig = "metrics-panel-display-mode-store.data"
    else:
        trig = ""
    n = r.get("seq")
    skip = bool(trig) and trig.startswith((LANE, "fast-update-interval")) and bool(n) and n % MOD != 0
    return not skip

def parent_gate(r):
    ch = r.get("changed") or []
    trig = ch[0] if ch else ""
    n = r.get("n_intervals")
    skip = bool(trig) and str(trig).startswith((LANE, "fast-update-interval")) and bool(n) and n % MOD != 0
    return not skip

for f in sys.argv[1:]:
    with open(f) as fh:
        d = json.load(fh)
    for leg in d["legs"]:
        reqs = leg["requests"]
        gate = merge_gate if any("seq" in r for r in reqs) else parent_gate
        dis = [r for r in reqs if gate(r) != r.get("fetch")]
        multi = [r for r in reqs if len(r.get("changed") or []) > 1]
        print(f.rsplit("/", 1)[-1], leg["label"], "requests", len(reqs), "gate", gate.__name__, "disagree", len(dis), "multi-changed", len(multi), "fetch", sum(bool(r.get("fetch")) for r in reqs))
        for r in dis[:5]:
            print("   ", r)
