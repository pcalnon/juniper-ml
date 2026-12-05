# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12a2.a3XwwV/bin/census_reader.py
# Written by Lane 12-A2 (measurement re-creation, raw-evidence-first), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/unused-local-variable: a binding nothing reads is gone or marked unread; py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Lane 12-A2's own reader of the F-058 census v2 transcripts (raw.req folded independently).

Record semantics, from 2026-10-04_f058_census_v2_shim.py:
  [t_ms, 'W', id, 0]      AddWatched of a FEED request (enters watched)
  [t_ms, 'A', id, props]  RemoveWatched + AddExecuted in one dispatch (answered); props = #keys in executionResult.data
  [t_ms, 'X', id, 0]      RemoveWatched without AddExecuted and not re-added (evicted)
  [t_ms, 'R', id, 0]      RemoveWatched + AddWatched in the same dispatch (pruned & re-added; still in flight)
raw.lane: [t_ms, before, after, action types]  -- every change of the lane's `disabled`
raw.fires: [t_ms, lane_before, disabledSince]  -- watchdog AddExecuted with disabled false
raw.gate: [t_ms, lane_before, value]           -- gate AddExecuted writing the lane
"""
import json
import statistics
import sys
from collections import Counter


def fold(req):
    recs = {}
    order = []
    kinds = Counter()
    anomalies = []
    for t, k, rid, p in req:
        kinds[k] += 1
        if rid not in recs:
            recs[rid] = {"id": rid, "tW": None, "end": None, "tEnd": None, "props": None, "nW": 0, "nR": 0, "after_end": []}
            order.append(rid)
        r = recs[rid]
        if k == "W":
            r["nW"] += 1
            if r["tW"] is None:
                r["tW"] = t
            else:
                anomalies.append(("second W", rid, t))
        elif k == "R":
            r["nR"] += 1
        elif k in ("A", "X"):
            if r["end"] is None:
                r["end"], r["tEnd"], r["props"] = k, t, p
            else:
                r["after_end"].append((k, t, p))
                anomalies.append(("second end", rid, k, t))
        else:
            anomalies.append(("unknown kind", k))
    return recs, order, kinds, anomalies


def med(xs):
    return statistics.median(xs) if xs else None


def upper_med(xs):
    xs = sorted(xs)
    return xs[len(xs) // 2] if xs else None


def window(recs, lo, hi, t_close):
    """Census rule: entered [lo,hi), ended by hi.  Also: all entered in [lo,hi) whatever their end."""
    entered = [r for r in recs.values() if r["tW"] is not None and lo <= r["tW"] < hi]
    scored = [r for r in entered if r["end"] is not None and r["tEnd"] <= hi]
    ans = [r for r in scored if r["end"] == "A"]
    ev = [r for r in scored if r["end"] == "X"]
    open_at_hi = [r for r in entered if r["end"] is None or r["tEnd"] > hi]
    t_ans = sorted(r["tEnd"] for r in ans)
    gaps = [b - a for a, b in zip(t_ans, t_ans[1:])]
    infl = [r["tEnd"] - r["tW"] for r in scored]
    return {
        "entered": len(entered),
        "resolved": len(scored),
        "answered": len(ans),
        "answered_with_props": sum(1 for r in ans if r["props"]),
        "evicted": len(ev),
        "still_open_at_window_end": len(open_at_hi),
        "gap_median": med(gaps),
        "gap_upper_median": upper_med(gaps),
        "gap_min": min(gaps) if gaps else None,
        "gap_max": max(gaps) if gaps else None,
        "inflight_median": med(infl),
        "inflight_max": max(infl) if infl else None,
    }


def lane_episodes(lane, t_close):
    """Disabled episodes: from a change to True until the next change to False (or close)."""
    eps = []
    cur = None
    for t, b, a, types in lane:
        if a is True and cur is None:
            cur = t
        elif a is not True and cur is not None:
            eps.append((cur, t, t - cur))
            cur = None
    if cur is not None:
        eps.append((cur, None, None))
    return eps


def main():
    for path in sys.argv[1:]:
        with open(path) as fh:
            d = json.load(fh)
        raw = d["raw"]
        recs, _order, kinds, anomalies = fold(raw["req"])
        t_last = max(x[0] for x in raw["req"]) if raw["req"] else None
        print("=" * 100)
        print(path.rsplit("/", 1)[-1], "| canopy", d.get("canopy"), "| served_sha", d.get("served_sha"), "| args", {k: v for k, v in d["args"].items() if k in ("settle", "baseline", "window", "idle")})
        print("record kinds:", dict(kinds), "| distinct ids:", len(recs), "| anomalies:", anomalies[:10], "| errors:", raw.get("errors"), "| installed:", raw.get("installed"), "| dispatches:", raw.get("dispatches"))
        A = [r for r in recs.values() if r["end"] == "A"]
        X = [r for r in recs.values() if r["end"] == "X"]
        O = [r for r in recs.values() if r["end"] is None]
        noW = [r for r in recs.values() if r["tW"] is None]
        print(f"WHOLE: requests={len(recs)} answered={len(A)} (with props {sum(1 for r in A if r['props'])}) evicted={len(X)} open_at_close={len(O)} no_W={len(noW)} last_record_t={t_last}")
        if O:
            print("   open at close:", [(r['id'], r['tW']) for r in O])
        if X:
            print("   evicted:", [(r['id'], r['tW'], r['tEnd']) for r in X])
        Rr = [r for r in recs.values() if r["nR"]]
        if Rr:
            print("   requests with R records:", [(r['id'], r['nR'], r['tW'], r['end'], r['tEnd']) for r in Rr])
        infl = [r["tEnd"] - r["tW"] for r in recs.values() if r["end"] is not None and r["tW"] is not None]
        print(f"   in-flight (W->end) over all ended: n={len(infl)} median={med(infl)} max={max(infl) if infl else None} min={min(infl) if infl else None}")
        props = Counter(r["props"] for r in A)
        print("   props distribution of answers:", dict(props))
        # windows
        wins = [("baseline", d["baseline_window_ms"][0], d["baseline_window_ms"][1])]
        W = d["args"]["window"] * 1000
        for tr in d["triggers"]:
            if "t_ms" in tr:
                wins.append((tr["name"], tr["t_ms"], tr["t_ms"] + W))
                wins.append((tr["name"] + "-late", tr["t_ms"] + W / 2, tr["t_ms"] + W))
            else:
                print("   trigger without t_ms:", tr)
        wins.append(("idle", d["idle_window_ms"][0], d["idle_window_ms"][1]))
        for name, lo, hi in wins:
            st = window(recs, lo, hi, t_last)
            print(f"   [{name:14s}] [{lo:.0f},{hi:.0f}) {st}")
        # triggers' own recorded fields
        for tr in d["triggers"]:
            print("   trigger rec:", {k: v for k, v in tr.items() if k != "stats"}, "| census stats:", {k: tr.get("stats", {}).get(k) for k in ("resolved", "answered", "evicted", "cadence_ms_median", "verdict")})
        print("   census baseline:", d.get("baseline"))
        print("   census idle:", {k: v for k, v in d.get("idle", {}).items()})
        print("   fires:", raw["fires"], "| all_fires:", d.get("all_fires"))
        print("   gate writes:", raw["gate"])
        lane = raw["lane"]
        print(f"   lane changes: {len(lane)}; types:", Counter(x[3] for x in lane).most_common(8))
        if len(lane) <= 12:
            for x in lane:
                print("      ", x)
        eps = lane_episodes(lane, t_last)
        lens = [e[2] for e in eps if e[2] is not None]
        print(f"   disabled episodes: {len(eps)}; closed={len(lens)} median_len={med(lens)} max_len={max(lens) if lens else None} min_len={min(lens) if lens else None}; open-at-close={[e for e in eps if e[2] is None]}")


if __name__ == "__main__":
    main()
