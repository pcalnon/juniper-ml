# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF2/gaps.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""From a record_types.py output: print gaps of more than N seconds between consecutive timed records (line, type, time
before and after).  Usage: python3 -B gaps.py <record_types output> [seconds, default 300]"""
import sys
from datetime import datetime


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


path = sys.argv[1]
lim = float(sys.argv[2]) if len(sys.argv) > 2 else 300
prev = None
for raw in _p16_lines(path, encoding="utf-8"):
    parts = raw.split()
    if len(parts) != 3 or parts[2] == "None" or not parts[0].isdigit():
        continue
    t = datetime.fromisoformat(parts[2].replace("Z", "+00:00"))
    if prev and (t - prev[2]).total_seconds() > lim:
        print(f"gap {(t - prev[2]).total_seconds():.0f}s: line {prev[0]} {prev[1]} {prev[2].isoformat()} -> line {parts[0]} {parts[1]} {parts[2]}")
    prev = (parts[0], parts[1], t)
