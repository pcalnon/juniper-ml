# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF2/answers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""From an ask-sweep output, print for the given output lines each chosen option ('"="<label>"' runs) only, masked."""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
lines = _p16_read(sys.argv[1], encoding="utf-8").split("\n")
for n in (int(x) for x in sys.argv[2:]):
    s = lines[n - 1]
    picks = re.findall(r'"="(.*?)"(?:,|\.|$| )', s)
    print(n, s[:40], "| picks:", [EMAIL.sub("<email>", p)[:120] for p in picks], "| tail:", EMAIL.sub("<email>", s[-160:]))
