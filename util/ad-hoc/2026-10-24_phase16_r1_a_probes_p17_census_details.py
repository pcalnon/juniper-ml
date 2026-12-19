# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-A (replay and re-derivation) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p17_census_details.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-A probe 17: census transcript details with the archived shim's classify:
  * answers carrying props (the store written) per transcript (1 of 304, 1 of 303, 1 of 263 claimed);
  * the clamp edge: requests in flight when the clamp was set (run 2 request 139 answered 0.58 s after 659.86 s;
    demo merge request 250 answered 0.30 s after the set);
  * the demo parent's requests 109 and 110 (W 252.65 s / 253.13 s; lane disabled since 252.65 s; T-tab gate write 250.27 s);
  * T-gate fire time on the control (fires 15 s and 75 s after it).
Run from the scratch run/ directory (the shim is loaded by path)."""
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(sys.argv[1])
spec = importlib.util.spec_from_file_location("shim", HERE / "2026-10-04_f058_census_v2_shim.py")
shim = importlib.util.module_from_spec(spec)
sys.modules["shim"] = shim
spec.loader.exec_module(shim)

for fn in sys.argv[2:]:
    res = json.loads(Path(fn).read_text())
    recs = shim.classify(res["raw"]["req"])
    ended = [r for r in recs.values() if r["tW"] is not None and r["end"] is not None]
    ans = [r for r in ended if r["end"] == "A"]
    withprops = [r for r in ans if r.get("props")]
    print(f"===== {Path(fn).name}: answered {len(ans)}, with props {len(withprops)}; keys of a record: {sorted(next(iter(recs.values())).keys())}")
    gate = res["raw"].get("gate") or []
    lane = res["raw"].get("lane") or []
    print(f"  gate writes {len(gate)}: first few {gate[:6]}")
    trig = res.get("triggers", [])
    for t in trig:
        print(f"  trigger {t.get('name')}: t_ms {t.get('t_ms')} verdict {t.get('verdict')} stats-verdict {(t.get('stats') or {}).get('verdict')} clamp {t.get('clamp_applied', t.get('clamp'))} keys {sorted(t.keys())[:12]}")
    # clamp edge: gate writes of True (clamp set) and the request in flight then
    sets = [g for g in gate if (isinstance(g, list) and len(g) >= 2 and g[1] is True) or (isinstance(g, dict) and g.get("v") is True)]
    print(f"  gate True writes: {sets[:4]}")
    for g in sets[:2]:
        t = g[0] if isinstance(g, list) else g.get("t")
        inflight = [(k, r["tW"], r["tEnd"], r["end"]) for k, r in recs.items() if r["tW"] is not None and r["tW"] <= t and (r["tEnd"] is None or r["tEnd"] >= t)]
        print(f"   at clamp set {t}: in flight {inflight}; answered after set by {[round((x[2]-t)/1000, 2) for x in inflight if x[2]]}")
    if "demo-training-parent" in fn:
        for k, r in recs.items():
            if r["tW"] is not None and 252000 <= r["tW"] <= 256000:
                print(f"  request {k}: {r}")
        print("  lane records 249000-256000:", [x for x in lane if isinstance(x, list) and 249000 <= x[0] <= 256000])
        print("  gate writes 245000-256000:", [g for g in gate if (g[0] if isinstance(g, list) else g.get('t', 0)) and 245000 <= (g[0] if isinstance(g, list) else g.get('t')) <= 256000])
