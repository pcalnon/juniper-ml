# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4A (replay and re-derivation of round 3's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p04_fi_gaps_fires.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4A probe p04: re-derive, from the two failure-injection JSONs, every injection's gap (failure to next
request), the watchdog fires recorded for it (run 2's shim only), and how long after the last fire before the next
request the next request came.

Claims checked (ledger 45f3281f, F-CANOPY-070 and What this phase adds): on the parent, run 2's three gaps are
22.8, 37.5 and 40.5 s, each ending 2.3-2.4 s after a recorded watchdog fire; run 1's gap is 7.1 s with no fire
recorded; the range on the parent is 7.1-40.5 s.
"""
import json
from pathlib import Path

EV = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR4A/evidence/reports/e2e-canopy-2026-09-02/pacer-merged-live")

for name in ["2026-10-10_failure_injection.json", "2026-10-10_failure_injection_run2_shim.json"]:
    d = json.loads((EV / name).read_text(encoding="utf-8"))
    print("=====", name, "| started", d.get("started_utc"), "| finished", d.get("finished_utc"))
    if "shim" in d["args"]:
        print("  args.shim:", d["args"]["shim"], "| schedule_items:", d["args"].get("schedule_items"))
    for leg in d["legs"]:
        print(f"  leg {leg['label']} base={leg['base']} served={leg['served'].get('git_sha', '')[:8]} shim={'shim' in leg}")
        for k, inj in enumerate(leg["injections"]):
            fail_t = inj["fail"]["t"]
            nxt = inj.get("next") or {}
            fires = inj.get("fires_s")
            lane_ch = inj.get("lane_changes")
            line = (f"    inj{k} lane={inj['lane']} kind={inj['kind']} fail_t={fail_t} gap_s={inj.get('gap_s')} "
                    f"next.dt_s={nxt.get('dt_s')} next.reason={nxt.get('reason')} next.lane={nxt.get('lane')} verdict={inj.get('verdict')}")
            print(line)
            if fires is not None:
                print(f"       fires_s={fires} lane_changes={lane_ch}")
                gap = inj.get("gap_s")
                if fires and gap is not None:
                    before = [f for f in fires if f <= gap]
                    if before:
                        print(f"       last fire before next request: {before[-1]} s; next request {round(gap - before[-1], 3)} s after it")
            else:
                print("       (no fires_s key: run without the shim)")
