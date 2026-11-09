# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/g5_by_round.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R33A (probes fork): group the G5-marked files (tool marker on line 1 or 2, hand marker on lines 2-6) of a
``git grep -n 'gate G5' <rev> -- util/ad-hoc`` output by round and lane, to check h1025's per-round account. Usage:
    python3 -B g5_by_round.py <grep -n output>
"""

import re
import sys
from collections import Counter, defaultdict


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()



def main():
    hits = defaultdict(list)
    for raw in _p16_read(sys.argv[1], encoding="utf-8", errors="replace").splitlines():
        _rev, f, n, text = raw.split(":", 3)
        hits[f].append((int(n), text))
    groups = Counter()
    hand_groups = Counter()
    for f, lst in hits.items():
        tool = any(n <= 2 and t.startswith("# Rewritten") and "home_path_literal_rewrite" in t for n, t in lst)
        hand = any(2 <= n <= 6 and t.startswith("# Edited ") and "by hand for gate G5" in t for n, t in lst)
        if not (tool or hand):
            continue
        name = f.rsplit("/", 1)[1]
        m = re.match(r"(\d{4}-\d{2}-\d{2})_phase16_r(\d+)_([a-z])_", name)
        key = f"round {m.group(2)} lane {m.group(3)}" if m else f"date {name[:10]} (no phase16 round)"
        groups[key] += 1
        if hand:
            hand_groups[key] += 1
    tot = 0
    for key in sorted(groups, key=lambda k: (k.split()[0], int(k.split()[1]) if k.startswith("round") else 0, k)):
        tot += groups[key]
        print(f"{key}: {groups[key]}" + (f" (hand {hand_groups[key]})" if hand_groups[key] else ""))
    print(f"total {tot}, hand {sum(hand_groups.values())}")


if __name__ == "__main__":
    main()
