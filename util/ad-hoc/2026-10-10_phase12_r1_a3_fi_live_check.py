# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12A3.NUjtl1/work/fi_live_check.py
# Written by Lane 12-A3 (instrument adequacy), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Analyse the lane 12-A3 variant's live run: time base (route Python time vs page Date.now()) and failure reach."""
import json, statistics, sys

with open(sys.argv[1]) as fh:
    d = json.load(fh)
for leg in d["legs"]:
    label = leg["label"]
    print(f"===== {label} serves {leg['served']}")
    for inj in leg["injections"]:
        print(f"  INJ {inj['lane']}/{inj['kind']}: {inj.get('verdict')} ({inj.get('why')}); fires_s={inj.get('fires_s')} lane_changes={[(c['dt_s'], c['before'], c['after'], c['actions'][:30]) for c in inj.get('lane_changes') or []]}")
    fetch = leg.get("lane12A3_fetch") or []
    shim = leg.get("lane12A3_shim") or {}
    routes = leg["requests"]

    def key(r):
        return (r["lane"], r.get("seq") if r.get("seq") is not None else r.get("n_intervals") if "n_intervals" in r else r.get("n"))

    pkey = {}
    for f in fetch:
        k = (f["lane"], f["seq"] if f.get("seq") is not None else f.get("n"))
        pkey.setdefault(k, []).append(f)
    offs, unmatched, dup = [], 0, 0
    for r in routes:
        k = key(r)
        cands = pkey.get(k, [])
        if not cands:
            unmatched += 1
            continue
        if len(cands) > 1:
            dup += 1
        f = min(cands, key=lambda f: abs(r["t"] * 1000 - f["t"]))
        offs.append(r["t"] * 1000 - f["t"])
    print(f"  route records {len(routes)}, page fetch records {len(fetch)}, matched {len(offs)}, unmatched {unmatched}, keys with >1 page fetch {dup}")
    if offs:
        print(f"  TIME BASE route(time.time) - page(Date.now) at the same request, ms: min {min(offs):.0f} median {statistics.median(offs):.0f} max {max(offs):.0f}")
    # shim W records of the FEED (metrics lane) vs route records of the metrics lane, matched in order of time
    if shim and shim.get("req"):
        t0 = shim["t0"]
        W = sorted(t + t0 for t, k, _id, _p in shim["req"] if k == "W")
        rm = sorted(r["t"] * 1000 for r in routes if r["lane"] == "metrics")
        o2 = []
        for rt in rm:
            prior = [w for w in W if w <= rt + 5]
            if prior:
                o2.append(rt - prior[-1])
        print(f"  TIME BASE route - shim W (shim t0 + W), metrics lane, nearest W at or before the route: n {len(o2)} min {min(o2):.0f} median {statistics.median(o2):.0f} max {max(o2):.0f} ms; W count {len(W)} vs route metrics {len(rm)}")
        ends = {}
        for t, k, rid, p in shim["req"]:
            if k in ("A", "X") and rid not in ends:
                ends[rid] = (k, p)
        print(f"  shim ends: A {sum(1 for v in ends.values() if v[0] == 'A')} (props>0 {sum(1 for v in ends.values() if v[0] == 'A' and v[1])}), X {sum(1 for v in ends.values() if v[0] == 'X')}")
    # failure reach: the page's view of each lane fetch
    bad = [f for f in fetch if f.get("err") or (f.get("status") not in (200, 204, None))]
    pending = [f for f in fetch if "status" not in f and "err" not in f]
    print(f"  page saw non-OK/rejected lane fetches: {[(f['lane'], f.get('seq') if f.get('seq') is not None else f.get('n'), f.get('status'), (f.get('err') or '')[:40]) for f in bad]}")
    print(f"  page lane fetches still pending at dump: {len(pending)}; statuses: { {s: sum(1 for f in fetch if f.get('status') == s) for s in sorted({f.get('status') for f in fetch if 'status' in f})} }")
    for inj in leg["injections"]:
        fl = inj.get("fail") or {}
        k = (fl.get("lane"), fl.get("seq") if fl.get("seq") is not None else fl.get("n_intervals"))
        pf = pkey.get(k, [])
        nx = inj.get("next") or {}
        kn = (nx.get("lane"), nx.get("seq") if nx.get("seq") is not None else nx.get("n_intervals"))
        pn = pkey.get(kn, [])
        print(f"  injection {inj['lane']}/{inj['kind']} on {k}: page saw {[(p.get('status'), (p.get('err') or '')[:30]) for p in pf]}; next {kn}: page saw {[(p.get('status'), (p.get('err') or '')[:30]) for p in pn]}")
