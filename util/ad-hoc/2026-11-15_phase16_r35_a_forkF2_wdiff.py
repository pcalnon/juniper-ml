# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF2/wdiff.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Word diff of two files: print each changed run of words with a few words of context, emails masked."""
import difflib
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
a = _p16_read(sys.argv[1], encoding="utf-8").split()
b = _p16_read(sys.argv[2], encoding="utf-8").split()
ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 6
for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
    if op == "equal":
        continue
    s = f"{op}: …{' '.join(a[max(0, i1 - ctx):i1])} [-{' '.join(a[i1:i2])}-] {{+{' '.join(b[j1:j2])}+}} {' '.join(a[i2:i2 + ctx])}…"
    print(EMAIL.sub("<email>", s)[:700])
