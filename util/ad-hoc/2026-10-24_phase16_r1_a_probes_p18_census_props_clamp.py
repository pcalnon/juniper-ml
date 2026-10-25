# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-A (replay and re-derivation) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p18_census_props_clamp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-A probe 18: (a) the distribution of `props` (keys in the answer's data) per census transcript, so
"wrote the store in 1 of 304 / 1 of 303 / 1 of 263" can be read (on the merge an answer carries the ack, so a
store write is props == 2); (b) the clamp edge: gate records are [t, lane_before, value_written]; a clamp set is a
write of True. For each set, the feeder request in flight then and how long after the set it ended; and the
release (the next write of False) and its distance from the set; (c) each trigger's `took`.
"""
import collections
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
    ans = [r for r in recs.values() if r["tW"] is not None and r["end"] == "A"]
    dist = collections.Counter(r["props"] for r in ans)
    print(f"===== {Path(fn).name}: answered {len(ans)}; props distribution {dict(dist)}; feed {res.get('args', {}).get('feed')}")
    gate = res["raw"]["gate"]
    print(f"  gate records: {gate}")
    for i, (t, before, v) in enumerate(gate):
        if v is True:
            rel = next((g for g in gate[i + 1:] if g[2] is False), None)
            inflight = [(k, r["tW"], r["tEnd"], r["end"]) for k, r in recs.items() if r["tW"] is not None and r["tW"] <= t and (r["tEnd"] is None or r["tEnd"] >= t)]
            print(f"  clamp set at {t} (lane before {before}); release {rel} -> {round((rel[0]-t)/1000, 1) if rel else None} s after; in flight at set: {inflight}; ended after set by {[round((x[2]-t)/1000, 2) for x in inflight if x[2]]}")
    for trg in res.get("triggers", []):
        print(f"  trigger {trg.get('name')}: t_ms {trg.get('t_ms')} took {trg.get('took')} verdict {trg.get('verdict') or (trg.get('stats') or {}).get('verdict')}")
    fires = res.get("all_fires") or res["raw"].get("fires") or []
    tg = next((t for t in res.get("triggers", []) if t.get("name") == "T-gate"), None)
    if fires and tg and tg.get("t_ms"):
        print(f"  fires relative to T-gate ({tg['t_ms']}): {[round((f[0]-tg['t_ms'])/1000, 1) for f in fires]}")
