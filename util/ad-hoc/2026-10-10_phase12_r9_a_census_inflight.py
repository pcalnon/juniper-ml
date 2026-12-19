# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 9 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R9A.qrbWIB/bin/census_inflight.py
# Written by Lane 12-R9A (measurement re-creation, on round 8's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round9.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Lane 12-R9A: from a f058 census v2 transcript, the in-flight time per request and the windows' median cycles.

raw.req rows are [t_ms, kind, request_id, n_props]. In-flight = first terminal row's t minus the request's 'W' row's t.
Prints the kinds present, the in-flight median/max over answered requests, and each window's cadence_ms_median.
"""
import json
import statistics
import sys
from collections import Counter

for path in sys.argv[1:]:
    with open(path) as fh:
        d = json.load(fh)
    rows = d["raw"]["req"]
    kinds = Counter(r[1] for r in rows)
    start = {}
    infl = []
    for t, k, rid, *_ in rows:
        if k == "W" and rid not in start:
            start[rid] = t
        elif k != "W" and rid in start:
            infl.append((t - start.pop(rid)) / 1000.0)
    wins = {"baseline": d["baseline"]["cadence_ms_median"], "idle": d["idle"]["cadence_ms_median"]}
    for tr in d["triggers"]:
        if "stats" in tr:
            wins[tr["name"]] = tr["stats"]["cadence_ms_median"]
    cyc = sorted(v / 1000.0 for v in wins.values() if v)
    print(path, "kinds", dict(kinds), "terminal pairs", len(infl), "open", len(start))
    print(f"  in flight median {statistics.median(infl):.2f} s, max {max(infl):.2f} s")
    print("  window cadence medians (s):", {k: round(v / 1000.0, 2) for k, v in wins.items()}, f"range {cyc[0]:.1f}-{cyc[-1]:.1f}")
