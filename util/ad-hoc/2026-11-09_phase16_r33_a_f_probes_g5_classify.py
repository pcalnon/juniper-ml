# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/g5_classify.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed; renamed: rev -> _rev.
"""Lane 16P-R33A (probes fork): classify the ``git grep -n 'gate G5' <rev> -- util/ad-hoc`` output into files carrying
the G5 tool's marker on line 1 or 2 and files carrying a hand marker on lines 2-6, as round 32's fork's rd_g5_counts.py
classifies them on disk, but from a commit's grep output. Usage:
    python3 -B g5_classify.py <grep -n output> [<grep -n output of an earlier rev>]
Prints the counts, and the files new in the first relative to the second, by class.
"""

import sys
from collections import defaultdict


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()



def load(path):
    hits = defaultdict(list)
    for raw in _p16_read(path, encoding="utf-8", errors="replace").splitlines():
        _rev, f, n, text = raw.split(":", 3)
        hits[f].append((int(n), text))
    return hits


def classify(hits):
    tool, hand, other = set(), set(), set()
    for f, lst in hits.items():
        if any(n <= 2 and t.startswith("# Rewritten") and "home_path_literal_rewrite" in t for n, t in lst):
            tool.add(f)
        elif any(2 <= n <= 6 and t.startswith("# Edited ") and "by hand for gate G5" in t for n, t in lst):
            hand.add(f)
        else:
            other.add(f)
    return tool, hand, other


def main():
    a = load(sys.argv[1])
    ta, ha, oa = classify(a)
    print(f"{sys.argv[1]}: files {len(a)}; tool marker on line 1 or 2: {len(ta)}; hand marker lines 2-6: {len(ha)}; other: {len(oa)}")
    if len(sys.argv) > 2:
        b = load(sys.argv[2])
        tb, hb, ob = classify(b)
        print(f"{sys.argv[2]}: files {len(b)}; tool {len(tb)}; hand {len(hb)}; other {len(ob)}")
        for name, sa, sb in (("tool", ta, tb), ("hand", ha, hb), ("other", oa, ob)):
            new = sorted(sa - sb)
            gone = sorted(sb - sa)
            print(f"{name}: new {len(new)}, gone {len(gone)}")
            for f in new:
                print(f"  + {f}")
            for f in gone:
                print(f"  - {f}")
    print("hand-marked files:")
    for f in sorted(ha):
        print(f"  {f}")


if __name__ == "__main__":
    main()
