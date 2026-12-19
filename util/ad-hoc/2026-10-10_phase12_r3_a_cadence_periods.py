# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 3 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R3A.LICwzA/bin/cadence_periods.py
# Written by Lane 12-R3A (measurement re-creation, on round 2's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round3.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Recompute the full-refetch periods of a cadence JSON with my own fetch rule, and compare with the saved flags."""
import json
import statistics
import sys

MOD = 5
MODE_STORE = "metrics-panel-display-mode-store"

def my_fetch(r):
    if "seq" in r:
        if r.get("reason") == "extra":
            return True
        return r.get("reason") in ("tick", "stale") and isinstance(r.get("seq"), int) and r["seq"] % MOD == 0
    ch = r.get("changed") or []
    if any(str(c).startswith(MODE_STORE) for c in ch):
        return True
    n = r.get("n_intervals")
    return isinstance(n, int) and n > 0 and n % MOD == 0

def is_switch(r):
    return r.get("reason") == "extra" or any(str(c).startswith(MODE_STORE) for c in (r.get("changed") or []))

for f in sys.argv[1:]:
    with open(f) as fh:
        d = json.load(fh)
    for leg in d["legs"]:
        reqs = leg["requests"]
        dis = [r for r in reqs if my_fetch(r) != r.get("fetch")]
        print("##", f.rsplit("/", 1)[-1], leg["label"], "n_requests", len(reqs), "fetch flag disagreements", len(dis))
        reasons = {}
        for r in reqs:
            reasons[r.get("reason")] = reasons.get(r.get("reason"), 0) + 1
        print("   reasons", reasons, "switch requests", [(r.get("seq"), r.get("n_intervals"), r.get("reason"), r.get("t_s")) for r in reqs if is_switch(r)])
        mod = [r for r in reqs if my_fetch(r) and not is_switch(r)]
        gaps = [round((b["start_ms"] - a["start_ms"]) / 1000.0, 4) for a, b in zip(mod, mod[1:])]
        print("   modulus fetches", len(mod), [(r.get("seq", r.get("n_intervals")), r["t_s"]) for r in mod])
        print("   gaps", gaps)
        print("   n", len(gaps), "median", round(statistics.median(gaps), 3), "min", min(gaps), "max", max(gaps))
        above = [g for g in gaps if g > 10.0]
        print("   above 10 s:", len(above), sorted(above), "by under 0.04 s:", [g for g in above if g - 10.0 < 0.04])
        print("   saved full_refetch_period_s", leg.get("full_refetch_period_s"), "cycle", leg.get("cycle_ms"))
        # alternative: include the switch's fetch as first anchor
        allf = [r for r in reqs if my_fetch(r)]
        gaps2 = [round((b["start_ms"] - a["start_ms"]) / 1000.0, 4) for a, b in zip(allf, allf[1:])]
        print("   with switch included: n", len(gaps2), "above 10:", len([g for g in gaps2 if g > 10.0]), gaps2[:3])
