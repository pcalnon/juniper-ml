# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF2/body_eq.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Compare an archived probe's body (its first three header lines dropped, and a CodeQL/G5 header line if present) with
candidate source files; print which, if any, it equals.  Usage: python3 -B body_eq.py <archived> <cand> [<cand> ...]"""
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


arch = _p16_read(sys.argv[1], encoding="utf-8").split("\n")
body = arch[3:]
for c in sys.argv[2:]:
    src = _p16_read(c, encoding="utf-8").split("\n")
    print(f"{'EQUAL ' if body == src else 'differs'} {c} (archived body {len(body)} lines, source {len(src)})")
