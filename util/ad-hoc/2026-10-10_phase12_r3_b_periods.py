# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 3 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, tmp.ARbJPNm0rf/bin/periods.py
# Written by Lane 12-R3B (analysis review, adversarial, on round 2's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round3.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Re-derive the demo legs' full-refetch periods and the handler-gate agreement (round-3 lane, read-only)."""
import json
import statistics
import sys

MOD = 5
MODE_STORE = "metrics-panel-display-mode-store"


def canopy_merge_gate(r):
    # 25c5c887: _metrics_store_trigger (:8059-8064) then the gate at :8113, full mode assumed.
    reason = r.get("reason")
    if reason in ("tick", "stale"):
        trig = "metrics-store-interval.n_intervals"
    elif reason == "extra":
        trig = "metrics-panel-display-mode-store.data"
    else:
        trig = ""
    n = r.get("seq")
    skip = bool(trig) and trig.startswith(("metrics-store-interval", "fast-update-interval")) and bool(n) and n % MOD != 0
    return not skip


def canopy_parent_gate(r):
    # 4f69524b: trigger is the first changed prop id; gate as at the merge.
    changed = r.get("changed") or []
    trig = str(changed[0]) if changed else ""
    n = r.get("n_intervals")
    skip = bool(trig) and trig.startswith(("metrics-store-interval", "fast-update-interval")) and bool(n) and n % MOD != 0
    return not skip


for path in sys.argv[1:]:
    with open(path) as fh:
        d = json.load(fh)
    for leg in d["legs"]:
        reqs = leg["requests"]
        gate = canopy_merge_gate if any("seq" in r for r in reqs) else canopy_parent_gate
        dis = [r for r in reqs if gate(r) != r["fetch"]]
        multi = [r for r in reqs if len(r.get("changed") or []) > 1]
        reasons = {}
        for r in reqs:
            reasons[r.get("reason")] = reasons.get(r.get("reason"), 0) + 1
        modfetch = [r["start_ms"] for r in reqs if r["fetch"] and r.get("reason") != "extra" and not any(str(c).startswith(MODE_STORE) for c in (r.get("changed") or []))]
        gaps = [(b - a) / 1000.0 for a, b in zip(modfetch, modfetch[1:])]
        over = [round(g, 4) for g in gaps if g > 10.0]
        print(path, leg["label"], "requests", len(reqs), "fetch", sum(1 for r in reqs if r["fetch"]), "disagree", len(dis), "multi-changed", len(multi), "reasons", reasons)
        print("   gaps n", len(gaps), "median", round(statistics.median(gaps), 3) if gaps else None, "min", round(min(gaps), 3) if gaps else None, "max", round(max(gaps), 3) if gaps else None)
        print("   gaps", [round(g, 3) for g in gaps])
        print("   over 10 s:", len(over), over)
        print("   stored period:", leg.get("full_refetch_period_s"))
        seqs = [r.get("seq") for r in reqs if r.get("seq") is not None]
        print("   seq range", min(seqs, default=None), max(seqs, default=None), "first n_intervals", [r.get("n_intervals") for r in reqs[:3]])
