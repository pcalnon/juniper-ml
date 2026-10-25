# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-A (replay and re-derivation) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p11_full_cadence.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed, 0 unused import(s), 1 unread global(s) renamed.
"""Lane 16P-A probe 11: recompute the full-history table independently from the request records.

For each leg: lane cycle median (gaps between consecutive request starts), predicted-fetch and predicted-skip
round-trip ranges, full refetch period (median, range, n) from the modulus fetches only. The gate is re-implemented
here from the instrument's docstring (pacer: tick/stale with seq % 5 == 0, or extra; parent: n_intervals % 5 == 0
and > 0, or the mode switch's own request), and compared with the stored `fetch` flag.
"""
import json
import statistics
import sys
from pathlib import Path

MODE_STORE = "metrics-panel-display-mode-store"


def gate(r):
    if "seq" in r:
        if r.get("reason") == "extra":
            return True
        return r.get("reason") in ("tick", "stale") and isinstance(r.get("seq"), int) and r["seq"] % 5 == 0
    if any(str(c).startswith(MODE_STORE) for c in (r.get("changed") or [])):
        return True
    n = r.get("n_intervals")
    return isinstance(n, int) and n > 0 and n % 5 == 0


def rng(xs, scale=1.0, nd=1):
    xs = [x * scale for x in xs]
    return f"{round(min(xs), nd)}-{round(max(xs), nd)} (median {round(statistics.median(xs), nd)}, n {len(xs)})" if xs else "none"


for fn in sys.argv[1:]:
    d = json.loads(Path(fn).read_text())
    for leg in d["legs"]:
        W = leg["requests"]
        starts = [r["start_ms"] for r in W]
        gaps = [b - a for a, b in zip(starts, starts[1:])]
        mism = [r for r in W if gate(r) != r["fetch"]]
        fetch = [r for r in W if gate(r)]
        skip = [r for r in W if not gate(r)]
        mod = [r["start_ms"] for r in W if gate(r) and r.get("reason") != "extra" and not any(str(c).startswith(MODE_STORE) for c in (r.get("changed") or []))]
        per = [(b - a) / 1000 for a, b in zip(mod, mod[1:])]
        _unit = 1 / 1000 if "demo" in fn else 1
        print(f"{Path(fn).name} {leg['label']} served {leg['served']['git_sha'][:8]} requests {len(W)} gate-mismatches {len(mism)}")
        print(f"   cycle median {statistics.median(gaps)/1000:.2f} s, range {min(gaps)/1000:.2f}-{max(gaps)/1000:.2f}, n {len(gaps)}")
        print(f"   predicted fetches rtt (ms) {rng([r['rtt_ms'] for r in fetch], 1, 1)}")
        print(f"   predicted skips rtt (ms) {rng([r['rtt_ms'] for r in skip], 1, 1)}")
        print(f"   full refetch period s: median {round(statistics.median(per), 1)} range {round(min(per), 1)}-{round(max(per), 1)} n {len(per)}; periods {[round(p, 2) for p in per]}")
        print(f"   stored: cycle {leg.get('cycle_ms')} fetch {leg.get('rtt_fetch_ms')} skip {leg.get('rtt_skip_ms')} period {leg.get('full_refetch_period_s')}")
        print(f"   periods above 10 s: {[round(p, 3) for p in per if p > 10]}")
