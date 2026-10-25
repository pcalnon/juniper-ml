#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'manual_sentences.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R2A: for each manual copy given, report the line numbers of F-CANOPY-071's sentences (the cadences,
the dot's run-state colours, the store-every-second line, the latency claims) and of F-CANOPY-019's step 5."""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


PATTERNS = {
    "fast_1s": r"\*\*Fast Updates\*\* \(1 second\): Status indicators, training metrics",
    "slow_5s": r"\*\*Slow Updates\*\* \(5 seconds\): Network topology, decision boundaries, dataset",
    "store_every_second": r"Store updated every second",
    "lt100_latency": r"<100ms latency",
    "lt100_metric": r"<100ms for metric updates",
    "dot_active": r"Active",
    "dot_standby": r"Standby",
    "status_indicators_hdr": r"^#+ .*Status Indicators",
    "update_intervals_hdr": r"^#+ .*Update Intervals",
    "step5_staged": r"starts on the staged dataset",
}
for path in sys.argv[1:]:
    lines = _p16_read(path, encoding="utf-8").split("\n")
    out = {}
    for k, p in PATTERNS.items():
        hits = [i + 1 for i, ln in enumerate(lines) if re.search(p, ln)]
        out[k] = hits[:8]
    print(path.split("/")[-1], len(lines), "lines")
    for k, v in out.items():
        print(f"   {k:22} {v}")
