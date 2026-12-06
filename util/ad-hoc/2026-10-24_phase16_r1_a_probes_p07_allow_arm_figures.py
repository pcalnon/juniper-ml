# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-A (replay and re-derivation) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p07_allow_arm_figures.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-A probe 07: re-derive the allow-arm drive's figures from 2026-10-10_allow_arm_latency_drive.json."""
import calendar
import json
import statistics
import sys
import time
from pathlib import Path

d = json.loads(Path(sys.argv[1]).read_text())
for leg in d["legs"]:
    lab = leg["label"]
    A, D = leg["allow_samples"], leg["deny_samples"]
    print("=====", lab, leg["served"]["git_sha"][:8], "verdicts", leg["verdicts"])
    en = [s for s in A if s["button_disabled"] is False]
    print(f" allow samples {len(A)}; enabled {len(en)}; first enabled t_s {en[0]['t_s'] if en else None}; last sample t_s {A[-1]['t_s']} disabled={A[-1]['button_disabled']}")
    if en:
        first_i = A.index(en[0])
        after = A[first_i:]
        print(f"  samples from first enabled to end: {len(after)}; of them enabled {sum(1 for s in after if not s['button_disabled'])}; any disabled after first enable: {[s['t_s'] for s in after if s['button_disabled']][:10]}")
    live_flag = [s for s in A if s["is_running"] and s["flag"]]
    print(f"  samples with run live and flag on: {len(live_flag)}; of them disabled {sum(1 for s in live_flag if s['button_disabled'])}")
    notlive = [s for s in A if not (s["is_running"] and s["flag"])]
    print(f"  samples NOT (run live and flag on): {len(notlive)} {[ (s['t_s'], s['is_running'], s['flag']) for s in notlive][:6]}")
    bar = [s for s in A if s["status_text"] != "Stopped"]
    print(f"  first non-Stopped bar sample: {bar[0]['t_s'] if bar else None} {bar[0]['status_text'] if bar else ''}; bar texts {sorted(set(s['status_text'] for s in A))}")
    dd = [s for s in D if s["button_disabled"]]
    print(f"  deny samples {len(D)}; first disabled t_s {dd[0]['t_s'] if dd else None}; deny bar texts {sorted(set(s['status_text'] for s in D))}; first Stopped in deny {next((s['t_s'] for s in D if s['status_text']=='Stopped'), None)}")
    # epochs over the allow window
    print(f"  epochs: first {A[0]['epoch']} at {A[0]['t_s']}, last {A[-1]['epoch']} at {A[-1]['t_s']}: delta {A[-1]['epoch']-A[0]['epoch']} over {round(A[-1]['t_s']-A[0]['t_s'],1)} s -> {round((A[-1]['epoch']-A[0]['epoch'])/(A[-1]['t_s']-A[0]['t_s']),2)}/s")
    rt = leg["status_bar_round_trips"]
    ends = [r["response_end_ms"] for r in rt]
    starts = [r["t"] - r["response_end_ms"] / 1000 for r in rt]
    print(f"  round trips n {len(ends)} min {min(ends)/1000:.2f} max {max(ends)/1000:.2f} median {statistics.median(ends)/1000:.2f}; under 1 s: {sum(1 for e in ends if e < 1000)}")
    ss = sorted(starts)
    print(f"  derived starts (t - responseEnd): first {ss[0]:.3f}, second {ss[1]:.3f}: gap {ss[1]-ss[0]:.2f} s")
    tt = sorted(r["t"] for r in rt)
    print(f"  finish times: first {tt[0]:.3f}, second {tt[1]:.3f}: gap {tt[1]-tt[0]:.2f} s; last finish {tt[-1]:.3f}; last derived start {ss[-1]:.3f}; last finish - last start {tt[-1]-ss[-1]:.1f} s")
    t0 = calendar.timegm(time.strptime(leg["page_open_utc"], "%Y-%m-%dT%H:%M:%SZ"))
    print(f"  page_open_utc {leg['page_open_utc']} = {t0}; finish times relative to it: {[round(x - t0, 1) for x in tt[:8]]}")
    print(f"  derived starts relative to it: {[round(x - t0, 1) for x in ss[:8]]}")
    # round trip growth
    pairs = sorted(zip(starts, ends))
    print(f"  round trips in start order (s): {[round(e/1000,1) for _, e in pairs][:12]} ... {[round(e/1000,1) for _, e in pairs][-6:]}")
    # requests per second in the recorded starts
    if len(ss) > 2:
        span = ss[-1] - ss[0]
        print(f"  recorded starts span {span:.1f} s for {len(ss)} requests: {len(ss)/span:.2f}/s; window end at t0+90 = {t0+90}, deny end ~ t0+150")
