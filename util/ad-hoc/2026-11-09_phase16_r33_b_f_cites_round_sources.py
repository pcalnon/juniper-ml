#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_cites/round_sources.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R33B fork f_cites: for each round record in Phase 16's Consensus record, print the handoff names its
header paragraph (up to the first lane bullet) gives, in order, with the verbs around them.

Usage: python3 round_sources.py <ledger.md> <first_line> <last_line>
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


L = _p16_read(sys.argv[1], encoding="utf-8").splitlines()
a, b = int(sys.argv[2]), int(sys.argv[3])
starts = [i for i in range(a - 1, b) if re.match(r"^- \*\*Round [0-9]+\*\*", L[i])]
for k, s in enumerate(starts):
    e = starts[k + 1] if k + 1 < len(starts) else b
    # header paragraph: until first "  - **Lane" line
    j = s
    while j < e and not re.match(r"^  - \*\*Lane", L[j]):
        j += 1
    txt = " ".join(x.strip() for x in L[s:j])
    rn = re.match(r"^- \*\*Round ([0-9]+)\*\*", L[s]).group(1)
    hits = []
    for m in re.finditer(r"HANDOFF_[0-9-]+_canopy-phase16-[\w-]+?\.md", txt):
        ctx = txt[max(0, m.start() - 70):m.start()]
        hits.append((ctx[-70:], m.group(0)))
    print(f"Round {rn} (ledger :{s + 1}-{j}):")
    for c, h in hits:
        print(f"    ...{c!s} -> {h}")
