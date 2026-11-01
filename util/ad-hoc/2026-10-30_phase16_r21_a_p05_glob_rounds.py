# Archived 2026-10-30: Phase 16 review, round 21, Lane 16P-R21A (replay and re-derivation of round 20's generated pass, its spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p05_glob_rounds.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# Edited 2026-10-30 by hand for CodeQL (an unused import): line 14 imports Counter only (the CodeQL fixer refuses an import of several names); as archived it read "from collections import Counter, defaultdict".
"""Lane 16P-R21A probe 5: the CodeQL fixer's old and new date globs, per round label, against util/ad-hoc's names at a
commit; and the count of archived Phase 16 lane probes (``*_phase16_r<N>_{a,b,...}_*.py`` and the earlier forms).

Usage: python3 p05_glob_rounds.py <ls-tree name list>
"""

import fnmatch
import re
import sys
from collections import Counter
from pathlib import Path

names = [Path(x).name for x in Path(sys.argv[1]).read_text(encoding="utf-8").split("\n") if x.strip()]
p16 = [n for n in names if "_phase16_" in n and n.endswith(".py")]
labels = Counter()
for n in p16:
    m = re.match(r"\d{4}-\d{2}-\d{2}_phase16_(r\d+|[a-z0-9]+?)_", n)
    if m:
        labels[m.group(1)] += 1
print("phase16 .py names:", len(p16))
print("labels after phase16_ (count):", dict(sorted(labels.items(), key=lambda kv: (len(kv[0]), kv[0]))))
rounds = sorted([k for k in labels if re.fullmatch(r"r\d+", k)], key=lambda s: int(s[1:]))
for r in rounds:
    old = [n for n in p16 if fnmatch.fnmatchcase(n, f"2026-10-2[0-9]_phase16_{r}_*.py")]
    new = [n for n in p16 if fnmatch.fnmatchcase(n, f"2026-1[0-2]-[0-3][0-9]_phase16_{r}_*.py")]
    all_r = [n for n in p16 if re.match(rf"\d{{4}}-\d{{2}}-\d{{2}}_phase16_{r}_", n)]
    lanes = Counter(re.match(rf"\d{{4}}-\d{{2}}-\d{{2}}_phase16_{r}_([a-z]+\d*)_", n).group(1) if re.match(rf"\d{{4}}-\d{{2}}-\d{{2}}_phase16_{r}_([a-z]+\d*)_", n) else "?" for n in all_r)
    dates = sorted({n[:10] for n in all_r})
    extra = sorted(set(new) - set(all_r))
    missing = sorted(set(all_r) - set(new))
    print(f"{r:4s}: names {len(all_r):3d} lanes {dict(lanes)} dates {dates}; old glob {len(old):3d}; new glob {len(new):3d}; new-but-not-round {extra}; round-but-not-new {missing}")
# any other phase16 .py the new glob reaches for some label that is not a round
other = [n for n in p16 if not re.match(r"\d{4}-\d{2}-\d{2}_phase16_r\d+_", n)]
print("phase16 .py names without an r<N>_ label:", len(other))
for n in other:
    print("   ", n)
