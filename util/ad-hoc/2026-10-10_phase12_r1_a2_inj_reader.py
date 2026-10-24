# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12a2.a3XwwV/bin/inj_reader.py
# Written by Lane 12-A2 (measurement re-creation, raw-evidence-first), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Lane 12-A2's reader for the failure-injection transcripts: re-derive each injection's gap from the `requests` list."""
import json
import statistics
import sys


def bound(rtt):
    return min(120000, max(30000, 3 * (rtt or 0))) / 1000.0


for path in sys.argv[1:]:
    with open(path) as fh:
        d = json.load(fh)
    print("=" * 110)
    print(path.rsplit("/", 1)[-1], "| started", d.get("started_utc"), "finished", d.get("finished_utc"))
    print("args:", {k: v for k, v in d["args"].items() if k not in ("adhoc_dir",)})
    for leg in d["legs"]:
        reqs = leg["requests"]
        print("-" * 110)
        print("LEG", leg["label"], leg["base"], "served", leg["served"], "| shim", leg.get("shim"), "| max_rtt_ms_end", leg.get("max_rtt_ms_end"), "| n requests", len(reqs))
        lanes = {}
        for r in reqs:
            lanes.setdefault(r["lane"], []).append(r)
        for ln, rs in lanes.items():
            ts = [r["t"] for r in rs]
            gaps = [round(b - a, 3) for a, b in zip(ts, ts[1:])]
            print(f"  lane {ln}: n={len(rs)} first t={ts[0]} last t={ts[-1]} gap median={statistics.median(gaps) if gaps else None} max={max(gaps) if gaps else None}")
        t_first = min(r["t"] for r in reqs)
        for k, inj in enumerate(leg["injections"]):
            lane = inj["lane"]
            fail = inj.get("fail")
            if not fail:
                print(f"  inj{k} {lane}/{inj['kind']}: no fail ({inj.get('verdict')})")
                continue
            # locate the failed request in requests (same t and lane)
            lane_reqs = [r for r in reqs if r["lane"] == lane]
            idx = [i for i, r in enumerate(lane_reqs) if abs(r["t"] - round(fail["t"], 3)) < 0.0015]
            nxt = lane_reqs[idx[0] + 1] if idx and idx[0] + 1 < len(lane_reqs) else None
            prev = lane_reqs[idx[0] - 1] if idx and idx[0] > 0 else None
            my_gap = round(nxt["t"] - fail["t"], 3) if nxt else None
            # also: prior lane gaps before the failure
            rtt = inj.get("max_rtt_ms_before")
            print(f"  inj{k} {lane}/{inj['kind']}: fail t={fail['t']:.3f} (+{fail['t'] - t_first:.1f}s from first req) fail detail={ {kk: vv for kk, vv in fail.items() if kk not in ('t', 'lane', 'kind')} } | idx={idx}")
            print(f"        prev={ {kk: vv for kk, vv in (prev or {}).items() if kk != 'lane'} } (gap before fail {round(fail['t'] - prev['t'], 3) if prev else None})")
            print(f"        my next={ {kk: vv for kk, vv in (nxt or {}).items() if kk != 'lane'} } my_gap={my_gap} | recorded gap_s={inj.get('gap_s')} recorded next={inj.get('next')}")
            if leg["label"] == "pacer":
                print(f"        max_rtt_ms_before={rtt} -> bound {bound(rtt):.1f}s ; gap - bound = {round(my_gap - bound(rtt), 3) if my_gap is not None else None}")
            aft = inj.get("after") or []
            print(f"        after (first 6): {[(a.get('dt_s'), a.get('seq', a.get('n_intervals')), a.get('reason'), a.get('stale')) for a in aft[:6]]} ... n={len(aft)}")
            reasons = [a.get("reason") for a in aft]
            print(f"        later tick present: {any(x == 'tick' for x in reasons[1:])}")
            if "fires_s" in inj or "lane_changes" in inj:
                print(f"        fires_s={inj.get('fires_s')}")
                for c in inj.get("lane_changes") or []:
                    print(f"          lane change {c}")
            print(f"        verdict={inj.get('verdict')} why={inj.get('why')}")
