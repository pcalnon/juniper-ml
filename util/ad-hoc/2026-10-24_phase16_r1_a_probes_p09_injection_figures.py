# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-A (replay and re-derivation) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p09_injection_figures.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed, 0 unused import(s), 1 unread global(s) renamed.
"""Lane 16P-A probe 09: re-derive the failure-injection table and its derived figures.

For each injection: lane, kind, gap to the next request, the next request's reason/stale, the first later `tick`
(time from the failure and from the re-issue), and the bound read off the page before it (3 x max_rtt, floor 30 s).
"""
import json
import sys
from pathlib import Path

rows = []
for fn in sys.argv[1:]:
    d = json.loads(Path(fn).read_text())
    run = "run2" if "run2" in fn else "run1"
    for leg in d["legs"]:
        for inj in leg["injections"]:
            _fail = inj["fail"]
            after = inj["after"]
            nxt = inj["next"]
            tick = next((a for a in after if a.get("reason") == "tick"), None)
            mr = inj.get("max_rtt_ms_before")
            bound = None
            if leg["label"] == "pacer":
                bound = max(30000.0, 3 * (mr or 0))
                bound = min(bound, 120000.0)
            rows.append({
                "run": run, "leg": leg["label"], "lane": inj["lane"], "kind": inj["kind"], "gap": inj["gap_s"],
                "next_reason": nxt.get("reason"), "next_stale": nxt.get("stale"),
                "tick_from_fail": tick["dt_s"] if tick else None,
                "tick_from_reissue": round(tick["dt_s"] - nxt["dt_s"], 3) if tick and nxt else None,
                "max_rtt_before_s": round(mr / 1000, 2) if mr else None, "bound_s": round(bound / 1000, 2) if bound else None,
                "verdict": inj["verdict"], "why": inj.get("why"),
                "shim": {k: inj[k] for k in inj if k not in ("lane", "kind", "max_rtt_ms_before", "fail", "after", "gap_s", "next", "verdict", "why")},
            })
for r in rows:
    sh = json.dumps(r["shim"])[:300]
    print(f"{r['run']} {r['leg']:6} {r['lane']:7} {r['kind']:5} gap {r['gap']:6.3f} next {r['next_reason']}/{r['next_stale']} tick_from_fail {r['tick_from_fail']} tick_after_reissue {r['tick_from_reissue']} maxrtt {r['max_rtt_before_s']} bound {r['bound_s']} {r['verdict']} | {r['why']}")
    if r["shim"]:
        print("      shim:", sh)
m = [r for r in rows if r["leg"] == "pacer"]
print("merge gaps:", sorted(r["gap"] for r in m), "min", min(r["gap"] for r in m), "max", max(r["gap"] for r in m))
print("merge tick_from_fail:", sorted(r["tick_from_fail"] for r in m), "tick_after_reissue:", sorted(r["tick_from_reissue"] for r in m))
p = [r for r in rows if r["leg"] == "parent"]
print("parent gaps:", [(r["run"], r["lane"], r["kind"], r["gap"]) for r in p])
