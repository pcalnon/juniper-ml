# Archived 2026-10-29: Phase 16 review, round 19, Lane 16P-R19A (replay and re-derivation of round 18's generated pass, its template's assembly, records, probes and its two hand edits) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p05_citations.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 19, lane A, probe 05: where round 18's pass cites each source line.

Joins each SUBS entry's new text into one line (newlines and the indentation after them become one space) and
prints, for each citation token given, every place it occurs in a new text that its old text did not already hold
the same number of times, with 160 characters of context on each side. Also prints the R18_RECORD and R18_ARCHIVE
hits.

Usage: python3 p05_citations.py <pass.py> <token> [<token> ...]
"""

import importlib.util
import re
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("pass_mod", Path(sys.argv[1]))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def flat(s):
    return re.sub(r"\n[ >]*", " ", s)


for tok in sys.argv[2:]:
    print(f"===== {tok}")
    for k, (path, old, new) in enumerate(mod.SUBS):
        fo, fn = flat(old), flat(new)
        if fn.count(tok) > fo.count(tok):
            for m in re.finditer(re.escape(tok), fn):
                a, b = max(0, m.start() - 160), min(len(fn), m.end() + 80)
                print(f"  [{k}] {path.split('/')[-1][:30]}: ...{fn[a:b]}...")
