# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 2 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R2A.LFK2b7/bin/gate_check.py
# Written by Lane 12-R2A (measurement re-creation, on round 1's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round2.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Re-derive the full-mode cadence figures from the cadence transcripts with my own reader, and check each request's
recorded `fetch` against canopy's handler gate as written at the pins:

  merge 25c5c887 (dashboard_manager.py:8059-8064, :8113): trigger = interval if reason in (tick, stale), mode store if
  extra, "" otherwise; n = seq; SKIP iff full mode and trigger startswith interval and n truthy and n % 5 != 0.
  parent 4f69524b (:4772, :7945): trigger = changedPropIds[0] (dash's callback_context.triggered[0]); n = n_intervals;
  same SKIP rule.

The display mode is assumed full for every request in the window (the probe switched at t0 and read `full` at the
end); a request sent before the switch's State landed is flagged where its timing makes that possible (< 0.2 s).
"""
import json
import statistics
import sys

MOD = 5
LANE = "metrics-store-interval"


def handler_fetch_merge(r):
    reason = r.get("reason")
    trig = f"{LANE}.n_intervals" if reason in ("tick", "stale") else ("metrics-panel-display-mode-store.data" if reason == "extra" else "")
    n = r.get("seq")
    skip = bool(trig) and trig.startswith((LANE, "fast-update-interval")) and bool(n) and n % MOD != 0
    return not skip


def handler_fetch_parent(r):
    ch = r.get("changed") or []
    trig = ch[0] if ch else ""
    n = r.get("n_intervals")
    skip = bool(trig) and str(trig).startswith((LANE, "fast-update-interval")) and bool(n) and n % MOD != 0
    return not skip


def s(xs):
    return f"n {len(xs)}, median {statistics.median(xs):.1f}, min {min(xs):.1f}, max {max(xs):.1f}" if xs else "n 0"


for path in sys.argv[1:]:
    with open(path) as fh:
        d = json.load(fh)
    print("==", path.rsplit("/", 1)[-1])
    for leg in d["legs"]:
        reqs = sorted(leg["requests"], key=lambda r: r["start_ms"])
        merge = any("seq" in r for r in reqs)
        hf = handler_fetch_merge if merge else handler_fetch_parent
        disagree = [r for r in reqs if bool(r["fetch"]) != hf(r)]
        reasons = {}
        for r in reqs:
            k = (r.get("reason"), tuple(r.get("changed") or []))
            reasons[k] = reasons.get(k, 0) + 1
        early = [r for r in reqs if r["t_s"] < 0.2]
        starts = [r["start_ms"] for r in reqs]
        cyc = [b - a for a, b in zip(starts, starts[1:])]
        fe = [r["rtt_ms"] for r in reqs if hf(r)]
        sk = [r["rtt_ms"] for r in reqs if not hf(r)]
        switch_req = [r for r in reqs if (r.get("reason") == "extra") or any(str(c).startswith("metrics-panel-display-mode-store") for c in (r.get("changed") or []))]
        mod = [r["start_ms"] for r in reqs if hf(r) and r not in switch_req]
        gaps = [(b - a) / 1000 for a, b in zip(mod, mod[1:])]
        print(f" leg {leg['label']} {leg['served']['git_sha'][:8]}: {len(reqs)} requests; (reason, changedPropIds) kinds {reasons}")
        print(f"   recorded fetch vs handler gate: {len(disagree)} disagree {[(r.get('seq', r.get('n_intervals')), r.get('reason'), r.get('changed'), r['fetch']) for r in disagree][:5]}")
        print(f"   requests within 0.2 s of the switch: {[(r.get('seq', r.get('n_intervals')), r.get('reason'), r.get('changed'), r['t_s'], r['fetch']) for r in early]}")
        print(f"   seq/n values None or 0: {[r for r in reqs if not r.get('seq', r.get('n_intervals'))]}")
        print(f"   cycle ms {s(cyc)} | fetch rtt ms {s(fe)} | skip rtt ms {s(sk)} | full-refetch period s {s(gaps)}; switch requests {[(r.get('seq', r.get('n_intervals')), r['t_s']) for r in switch_req]}")
        print(f"   recorded: cycle {leg['cycle_ms']} fetch {leg['rtt_fetch_ms']} skip {leg['rtt_skip_ms']} period {leg['full_refetch_period_s']} verdict {leg.get('verdict')}")
        # overlap check
        if fe and sk:
            print(f"   ranges overlap: {max(min(fe), min(sk)) <= min(max(fe), max(sk))}")
