#!/usr/bin/env python
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-10
# Status      : ad-hoc — re-derivation of one review round's cited figures; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
"""Re-derive, from Phase 12's evidence transcripts, the figures round 1 of its review cited, before the ledger uses them.

The orchestrator does not take a lane's number on trust; each figure below goes into the canopy E2E ledger's Phase 12
only as this prints it. Read-only; run from the juniper-ml root:

    python3 -B util/ad-hoc/2026-10-10_phase12_round1_claim_checks.py

1. Completions under the Apply clamp (Lane 12-B2, finding 7): on each pacer census transcript, every feeder request
   in flight when the clamp was set (the gate's write of ``true``) and how it ended, and when the clamp was released.
   A request answered under the clamp with the lane still disabled until the release is a clamp that held.
2. The parent demo census's one eviction (Lane 12-B2, finding 14): request 109's and 110's times, the lane's state
   and every enable, fire and gate write between 109's entry and its late release.
3. The latency drive's start-up gap (Lanes 12-A2 and 12-B1): each status-bar request's start, reconstructed as its
   finish minus its round trip, and the gap from the first start to the second; and how long before the page closed
   the last recorded request started (Lane 12-A3, finding 1: the drive records only finished requests).
4. The failure injection's next ``tick`` (Lane 12-B1, finding 4): on the merge, the gap from each failure to the
   stale re-issue and to the first ``tick`` after it.
"""

import json
from pathlib import Path

EV = Path("reports/e2e-canopy-2026-09-02/pacer-merged-live")


def fold(raw_req):
    req = {}
    for t, kind, rid, _props in raw_req:
        r = req.setdefault(rid, {"id": rid, "tW": None, "tEnd": None, "end": None})
        if kind == "W" and r["tW"] is None:
            r["tW"] = t
        elif kind in ("A", "X") and r["end"] is None:
            r["end"], r["tEnd"] = kind, t
    return req


def clamp_completions():
    print("1. completions under the Apply clamp")
    for name in ("f058-census-25c5c887-run1.json", "f058-census-25c5c887-run2.json", "f058-census-demo-training-merge-25c5c887.json", "f058-census-demo-training-parent-4f69524b.json"):
        d = json.loads((EV / name).read_text(encoding="utf-8"))
        raw = d["raw"]
        sets = [t for t, _b, v in raw["gate"] if v is True]
        if not sets:
            print(f"  {name}: no gate write of true, so no clamp was set; gate writes {raw['gate']}")
            continue
        t_set = sets[0]
        t_rel = next((t for t, _b, v in raw["gate"] if v is False and t > t_set), None)
        req = fold(raw["req"])
        under = [r for r in req.values() if r["tW"] is not None and r["tW"] <= t_set and (r["tEnd"] is None or r["tEnd"] > t_set)]
        entered = [r for r in req.values() if r["tW"] is not None and t_set < r["tW"] < (t_rel or 10**12)]
        lane_after = [rec for rec in raw["lane"] if t_set <= rec[0] <= (t_rel or 10**12) + 5]
        print(f"  {name}: clamp set {t_set} ms, released {t_rel} ms ({(t_rel - t_set) / 1000 if t_rel else None} s)")
        for r in under:
            print(f"    in flight at the set: req {r['id']} entered {r['tW']}, ended {r['end']} at {r['tEnd']} ({r['tEnd'] - t_set if r['tEnd'] else None} ms after the set)")
        print(f"    requests that entered watched under the clamp: {sorted(r['id'] for r in entered)}")
        print(f"    lane records from the set to the release: {lane_after}")


def parent_eviction():
    print("2. the parent demo census's one eviction")
    d = json.loads((EV / "f058-census-demo-training-parent-4f69524b.json").read_text(encoding="utf-8"))
    raw = d["raw"]
    req = fold(raw["req"])
    for rid in (108, 109, 110, 111):
        r = req[rid]
        print(f"  req {rid}: entered {r['tW']}, ended {r['end']} at {r['tEnd']}")
    lo, hi = req[109]["tW"] - 3000, req[110]["tEnd"] + 100
    print(f"  lane records {lo}-{hi}: {[rec for rec in raw['lane'] if lo <= rec[0] <= hi]}")
    print(f"  fires {lo}-{hi}: {[f for f in raw['fires'] if lo <= f[0] <= hi]}")
    print(f"  gate writes {lo - 2000}-{hi}: {[g for g in raw['gate'] if lo - 2000 <= g[0] <= hi]}")
    tt = next(x for x in d["triggers"] if x["name"] == "T-tab")
    print(f"  T-tab fired {tt['t_ms']} on req {tt['open_request']}, clicks {tt.get('clicks_ms')}, took {tt.get('took')}; req 109 entered {req[109]['tW'] - tt['t_ms']} ms after it")


def drive_startup():
    print("3. the latency drive's status-bar requests")
    d = json.loads((EV / "2026-10-10_allow_arm_latency_drive.json").read_text(encoding="utf-8"))
    for leg in d["legs"]:
        rts = leg["status_bar_round_trips"]
        starts = sorted(x["t"] - x["response_end_ms"] / 1000 for x in rts)
        ends = sorted(x["t"] for x in rts)
        print(f"  {leg['label']}: n {len(rts)}; first start -> second start {starts[1] - starts[0]:.1f} s; first round trip {rts[0]['response_end_ms'] / 1000:.1f} s; second {sorted(rts, key=lambda x: x['t'] - x['response_end_ms'] / 1000)[1]['response_end_ms'] / 1000:.1f} s")
        print(f"    starts relative to the first: {[round(s - starts[0], 1) for s in starts][:12]}{' ...' if len(starts) > 12 else ''}")
        print(f"    last recorded start {starts[-1] - starts[0]:.1f} s and last finish {ends[-1] - starts[0]:.1f} s after the first start; page opened {leg.get('page_open_utc')}")


def next_tick():
    print("4. the merge's next tick after each injected failure")
    rows = []
    for name in ("2026-10-10_failure_injection.json", "2026-10-10_failure_injection_run2_shim.json"):
        d = json.loads((EV / name).read_text(encoding="utf-8"))
        for leg in d["legs"]:
            if leg["label"] != "pacer":
                continue
            for inj in leg["injections"]:
                a = inj["after"]
                stale = next(x["dt_s"] for x in a if x.get("reason") == "stale")
                tick = next(x["dt_s"] for x in a if x.get("reason") == "tick")
                rows.append((inj["lane"], inj["kind"], stale, tick, round(tick - stale, 2)))
    for r in rows:
        print(f"  {r[0]}/{r[1]}: stale re-issue {r[2]} s, first tick {r[3]} s, tick - stale {r[4]} s")
    print(f"  n {len(rows)}; tick - stale {min(r[4] for r in rows)}-{max(r[4] for r in rows)} s; first tick {min(r[3] for r in rows)}-{max(r[3] for r in rows)} s after the failure")


if __name__ == "__main__":
    clamp_completions()
    parent_eviction()
    drive_startup()
    next_tick()
