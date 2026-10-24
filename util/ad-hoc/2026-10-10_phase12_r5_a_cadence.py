# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 5 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R5A.a1GyI5/bin/cadence.py
# Written by Lane 12-R5A (measurement re-creation, on round 4's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round5.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Lane 12-R5A's own reader of the full-mode cadence transcripts: request-to-request gaps and alternatives."""
import json
import statistics as st
import sys


def summ(xs):
    if not xs:
        return "n=0"
    return f"n={len(xs)} median={st.median(xs):.1f} mean={st.mean(xs):.1f} min={min(xs):.1f} max={max(xs):.1f}"


for path in sys.argv[1:]:
    with open(path) as fh:
        d = json.load(fh)
    print("==", path, d.get("started_utc"), d.get("finished_utc"), "window", d["args"].get("window"))
    for leg in d["legs"]:
        reqs = leg["requests"]
        starts = [r["start_ms"] for r in reqs]
        assert starts == sorted(starts), "unsorted"
        gaps = [b - a for a, b in zip(starts, starts[1:])]
        ends = [r["start_ms"] + r["rtt_ms"] for r in reqs]
        egaps = [b - a for a, b in zip(ends, ends[1:])]
        reasons = {}
        for r in reqs:
            k = r.get("reason", "n/a(parent)")
            reasons[k] = reasons.get(k, 0) + 1
        # gaps excluding any gap that starts or ends on an 'extra' request
        gx = [b["start_ms"] - a["start_ms"] for a, b in zip(reqs, reqs[1:]) if a.get("reason") != "extra" and b.get("reason") != "extra"]
        # gaps between fetching requests only (data-changing answers)
        fstarts = [r["start_ms"] for r in reqs if r.get("fetch")]
        fgaps = [(b - a) / 1000 for a, b in zip(fstarts, fstarts[1:])]
        span = (starts[-1] - starts[0]) / 1000
        print(f" leg={leg['label']} base={leg['base']} sha={leg['served']['git_sha'][:8]} mode {leg['mode_before']['mode']}->{leg['mode_during']['mode']}")
        print(f"  requests={len(reqs)} reasons={reasons} span_first_to_last={span:.1f}s")
        print(f"  stored cycle_ms={leg['cycle_ms']}")
        print(f"  MY start-to-start gaps (ms): {summ(gaps)}")
        print(f"  MY end-to-end gaps (ms):     {summ(egaps)}")
        print(f"  MY gaps excluding 'extra' (ms): {summ(gx)}")
        print(f"  requests per s over first->last span: {(len(reqs)-1)/span:.3f} /s -> mean period {span/(len(reqs)-1):.3f} s")
        print(f"  fetching-request gaps (s): {summ(fgaps)} ; stored full_refetch_period_s={leg['full_refetch_period_s']}")
        print(f"  fetch count={sum(1 for r in reqs if r.get('fetch'))} skip count={sum(1 for r in reqs if not r.get('fetch'))}")
