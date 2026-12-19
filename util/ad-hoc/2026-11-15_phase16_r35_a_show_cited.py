# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'show_cited.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R35A: print cited line ranges of files, each line cut to 120 characters, lines holding '@' replaced by a
marker. Usage: python3 -B show_cited.py <file>:<a>[-<b>] [...]
"""

import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


for spec in sys.argv[1:]:
    path, rng = spec.rsplit(":", 1)
    a, _, b = rng.partition("-")
    a, b = int(a), int(b or a)
    lines = _p16_read(path, encoding="utf-8").split("\n")
    print(f"== {path.rsplit('/', 1)[-1]}:{a}-{b}")
    for n in range(a, b + 1):
        t = lines[n - 1] if n <= len(lines) else "<past end>"
        print(f"  {n}: {'<line holds @>' if '@' in t else t[:120]}")
