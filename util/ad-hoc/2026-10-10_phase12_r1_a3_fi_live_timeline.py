# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12A3.NUjtl1/work/fi_live_timeline.py
# Written by Lane 12-A3 (instrument adequacy), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Put each injection's events on ONE clock (page Date.now, epoch ms): the failed fetch's call and settle (page),
the route's stamp (Python time.time), the shim's W/A/X for the feeder and the lane's changes (page)."""
import json, sys

with open(sys.argv[1]) as fh:
    d = json.load(fh)
for leg in d["legs"]:
    fetch = leg["lane12A3_fetch"]
    shim = leg["lane12A3_shim"]
    t0 = shim["t0"]
    print(f"===== {leg['label']}")
    reqlog = [(t + t0, k, rid, p) for t, k, rid, p in shim["req"]]
    lane = [(t + t0, b, a, ty) for t, b, a, ty in shim["lane"]]
    fires = [(t + t0) for t, _b, _s in shim["fires"]]
    for inj in leg["injections"]:
        fl = inj["fail"]
        cnt = fl.get("seq") if fl.get("seq") is not None else fl.get("n_intervals")
        pf = [f for f in fetch if f["lane"] == fl["lane"] and (f["seq"] if f.get("seq") is not None else f.get("n")) == cnt][0]
        nx = inj["next"]
        ncnt = nx.get("seq") if nx.get("seq") is not None else nx.get("n_intervals")
        pn = [f for f in fetch if f["lane"] == nx["lane"] and (f["seq"] if f.get("seq") is not None else f.get("n")) == ncnt][0]
        T = pf["t"]
        print(f"  {inj['lane']}/{inj['kind']} (count {cnt}): page fetch call 0 ms; page saw it settle at +{pf['tEnd'] - T} ms ({pf.get('status') or pf.get('err')[:24]}); route stamp +{fl['t'] * 1000 - T:.0f} ms")
        print(f"     next request (count {ncnt}): page fetch call +{(pn['t'] - T) / 1000:.2f} s, route stamp +{(nx['t'] * 1000 - T) / 1000:.2f} s -> page-side gap {(pn['t'] - T) / 1000:.2f} s vs route gap {inj['gap_s']:.2f} s")
        lo, hi = T - 3000, pn["t"] + 500
        ev = [(t - T, f"lane {b}->{a} [{ty[:28]}]") for t, b, a, ty in lane if lo <= t <= hi and ty == ""]
        ev += [(t - T, f"shim {k} id{rid} props{p}") for t, k, rid, p in reqlog if lo <= t <= hi and inj["lane"] == "metrics"]
        ev += [(t - T, "WATCHDOG FIRE") for t in fires if lo <= t <= hi]
        for t, s in sorted(ev):
            print(f"       {t / 1000:+8.3f} s  {s}")
