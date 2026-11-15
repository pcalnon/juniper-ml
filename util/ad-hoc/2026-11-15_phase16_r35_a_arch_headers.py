# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'arch_headers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R35A, item 16: tally the archiver's header lines of the extracted round-34 archive (arch57/).

Prints the distinct shapes of header lines 1 and 3, and for line 2 the scratch path each names, grouped by kind.
Usage: python3 -B arch_headers.py <arch root>
"""

import re
import sys
from collections import Counter
from pathlib import Path

root = Path(sys.argv[1]) / "util/ad-hoc"
l1, l2kinds, l3 = Counter(), Counter(), Counter()
for p in sorted(root.iterdir()):
    if p.suffix not in (".py", ".bash"):
        continue
    lines = p.read_text(encoding="utf-8").split("\n")
    l1[re.sub(r"round 34, .*", "round 34, <lane>", lines[0])[:90]] += 1
    m = re.search(r"copied from the lane's scratch path '([^']+)'", lines[1])
    kind = "o" if "_r34_o_" in p.name else ("a" if "_r34_a_" in p.name else ("b" if "_r34_b_" in p.name else "other"))
    if m:
        top = m.group(1).split("/")[0] if "/" in m.group(1) else "(root)"
        l2kinds[(kind, top)] += 1
    else:
        l2kinds[(kind, "NO-PATH: " + lines[1][:80])] += 1
    l3[lines[2][:100]] += 1
for k, v in l1.most_common():
    print("L1", v, k)
for k, v in sorted(l2kinds.items()):
    print("L2", v, k)
for k, v in l3.most_common():
    print("L3", v, k)
