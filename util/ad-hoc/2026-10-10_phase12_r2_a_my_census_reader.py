# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 2 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R2A.LFK2b7/bin/my_census_reader.py
# Written by Lane 12-R2A (measurement re-creation, on round 1's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round2.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""My own reader of a census v2 transcript, written from the shim's record format (W/A/X/R req records; lane records
[t, before, after, types]; fires [t, before, since]; gate [t, before, value]) without the repo's classify/window_stats.

Prints: whole-transcript answered/evicted/open; per-window resolved/evicted/cycle (requests that ENTERED watched in the
window and ended by its end); in-flight median/max over ended requests; lane timeline from innermost records (thunk ''
or SET_LAYOUT; sorted by time) and, separately, from my own push-order walk; disabled episodes; per fire, enabled ms in
the prior 30 s and the request in flight; eviction runs (consecutive X in W order) and the fire/gate write nearest
before each run's first request's eviction; releases (lane true->false not within 2 ms of a gate write or a fire).
"""
import json
import statistics
import sys


def main(path, window_s=180.0):
    with open(path) as fh:
        d = json.load(fh)
    raw = d["raw"]
    reqs = {}
    for t, k, rid, props in raw["req"]:
        r = reqs.setdefault(rid, {"id": rid, "W": None, "end": None, "tEnd": None, "props": None})
        if k == "W":
            r["W"] = t if r["W"] is None else min(r["W"], t)
        elif k in ("A", "X"):
            if r["end"] is None:
                r["end"], r["tEnd"], r["props"] = k, t, props
        # R: still in flight; ignored
    entered = [r for r in reqs.values() if r["W"] is not None]
    ans = [r for r in entered if r["end"] == "A"]
    ev = [r for r in entered if r["end"] == "X"]
    op = [r for r in entered if r["end"] is None]
    print(f"{path.rsplit('/', 1)[-1]}: served {str(d.get('served_sha'))[:8]}; entered {len(entered)}, answered {len(ans)}, evicted {len(ev)}, open {len(op)}; answered with props {sum(1 for r in ans if r['props'])}")
    infl = sorted(r["tEnd"] - r["W"] for r in entered if r["tEnd"] is not None)
    print(f"  in flight (ended requests): n {len(infl)}, median {statistics.median(infl):.0f} ms (upper-median {infl[len(infl)//2]}), max {max(infl)} ms")

    def win(lo, hi):
        rows = sorted((r for r in entered if lo <= r["W"] < hi and r["end"] is not None and r["tEnd"] <= hi), key=lambda r: r["W"])
        a = sorted(r["tEnd"] for r in rows if r["end"] == "A")
        gaps = sorted(y - x for x, y in zip(a, a[1:]))
        return len(rows), sum(1 for r in rows if r["end"] == "X"), (gaps[len(gaps) // 2] if gaps else None), (statistics.median(gaps) if gaps else None)

    wins = [("baseline", *d["baseline_window_ms"])]
    for tr in d["triggers"]:
        if tr.get("t_ms") is not None and tr.get("verdict") != "MISSED":
            wins.append((tr["name"], tr["t_ms"], tr["t_ms"] + window_s * 1000))
    wins.append(("idle", *d["idle_window_ms"]))
    tot_r = tot_e = 0
    cyc = []
    for name, lo, hi in wins:
        n, e, c, cm = win(lo, hi)
        tot_r += n
        tot_e += e
        cyc.append(c)
        print(f"  window {name:8s} [{lo:.0f},{hi:.0f}): resolved {n}, evicted {e}, cycle upper-median {c} ms (true median {cm})")
    print(f"  scored windows: evicted {tot_e} / resolved {tot_r}; cycle range {min(cyc)}-{max(cyc)} ms")
    print(f"  triggers: {[(t['name'], t.get('t_ms'), t.get('took'), t.get('clamp_applied', t.get('clamp', '-')), t.get('verdict', (t.get('stats') or {}).get('verdict'))) for t in d['triggers']]}")
    lane = raw["lane"]
    inner = sorted(((t, i, b, a) for i, (t, b, a, ty) in enumerate(lane) if ty in ("", "SET_LAYOUT")), key=lambda x: (x[0], x[1]))
    # my push-order walk
    state = lane[0][1] if lane else None
    walk = []
    for i, (t, b, a, ty) in enumerate(lane):
        if b == state:
            walk.append((t, i, b, a))
            state = a
    print(f"  lane: {len(lane)} records; innermost changes {len(inner)}; my push-order walk {len(walk)}; same index sequence {[x[1] for x in inner] == sorted([x[1] for x in walk], key=lambda i: (lane[i][0], i))}")
    tl = [(t, a) for t, _i, _b, a in inner]
    breaks = sum(1 for x, y in zip(inner, inner[1:]) if y[2] != x[3])
    eps, start = [], None
    for t, a in tl:
        if a is True and start is None:
            start = t
        elif a is False and start is not None:
            eps.append(t - start)
            start = None
    print(f"  alternation breaks {breaks}; disabled episodes {len(eps)}, median {statistics.median(eps) if eps else None} ms (upper {sorted(eps)[len(eps)//2] if eps else None}), max {max(eps) if eps else None}")

    def enabled_in(lo, hi):
        en = 0
        cur = False
        last = lo
        for t, a in tl:
            if t <= lo:
                cur = a
                continue
            if t >= hi:
                break
            if cur is False:
                en += t - last
            cur, last = a, t
        if cur is False:
            en += hi - last
        return en

    for f in raw["fires"]:
        t = f[0]
        inflight = [r["id"] for r in entered if r["W"] <= t and (r["tEnd"] is None or r["tEnd"] > t)]
        print(f"  fire @{t}: before {f[1]}, since {f[2]}; enabled in prior 30 s {enabled_in(t - 30000, t)} ms; in flight {inflight}")
    # eviction runs, consecutive X in W order
    order = sorted(entered, key=lambda r: r["W"])
    runs, cur = [], []
    for r in order:
        if r["end"] == "X":
            cur.append(r["id"])
        else:
            if cur:
                runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    for run in runs:
        first = reqs[run[0]]
        fires_in = [f[0] for f in raw["fires"] if first["W"] <= f[0] <= first["tEnd"]]
        gates_in = [g for g in raw["gate"] if first["W"] <= g[0] <= first["tEnd"]]
        print(f"  eviction run {run} (len {len(run)}): first W {first['W']} X {first['tEnd']}; fires during its flight {fires_in}; gate writes during its flight {gates_in}")
    # releases: lane true->false innermost changes not within 2 ms of a gate write or fire
    gw = [g[0] for g in raw["gate"]] + [f[0] for f in raw["fires"]]
    rel = [t for t, _i, b, a in inner if b is True and a is False and not any(abs(t - x) <= 2 for x in gw)]
    print(f"  releases (true->false not a gate write/fire): {len(rel)}")
    print(f"  gate writes: {raw['gate']}")
    return d


if __name__ == "__main__":
    for p in sys.argv[1:]:
        main(p)
