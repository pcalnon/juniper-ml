# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF2/ctx.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Print each occurrence of any of the given literal strings in a file, with N characters of context, masked.
Usage: python3 -B ctx.py <file> <N> <literal> [<literal> ...]"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
path, n = sys.argv[1], int(sys.argv[2])
text = _p16_read(path, encoding="utf-8")
for lit in sys.argv[3:]:
    for m in re.finditer(re.escape(lit), text):
        line = text.count("\n", 0, m.start()) + 1
        s = text[max(0, m.start() - n):m.end() + n].replace("\n", " / ")
        print(f"[{lit}] line {line}: {EMAIL.sub('<email>', s)}")
