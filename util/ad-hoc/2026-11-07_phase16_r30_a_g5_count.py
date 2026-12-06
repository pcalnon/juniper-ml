# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'g5_count.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count G5 markers in a `git grep -n 'gate G5' <rev> -- util/ad-hoc` listing: the rewrite tool's marker (a line 1-3
comment beginning '# Rewritten ... for gate G5 ... by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py') and
hand markers (a comment line naming G5 and 'by hand'), one per file; print the counts and the files new against a
second listing.

Usage: python3 -I g5_count.py <listing at rev> [<listing at base>]
"""

import re
import sys
from pathlib import Path


def classify(path):
    tool, hand, other = {}, {}, {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        m = re.match(r"^[0-9a-f]+:(util/ad-hoc/[^:]+):(\d+):(.*)$", line)
        if not m:
            continue
        f, n, text = m.group(1), int(m.group(2)), m.group(3)
        if "home_path_literal_rewrite" in f or "home_path_literal" in f and "rewrite" in f:
            continue  # the tool itself
        s = text.lstrip()
        if not s.startswith("#"):
            other.setdefault(f, []).append(n)
            continue
        if s.startswith("# Rewritten") and "2026-10-24_phase16_home_path_literal_rewrite.py" in s:
            tool.setdefault(f, []).append(n)
        elif "by hand" in s.lower() or "hand" in s.lower():
            hand.setdefault(f, []).append(n)
        else:
            other.setdefault(f, []).append(n)
    return tool, hand, other


def main():
    tool, hand, other = classify(sys.argv[1])
    print(f"tool-marker files {len(tool)}, hand-marker files {len(hand)}, total {len(tool) + len(hand)}")
    multi = {f: v for f, v in {**tool, **hand}.items() if len(v) > 1}
    print(f"files with more than one marker line: {len(multi)} {sorted(multi.items())[:5]}")
    both = sorted(set(tool) & set(hand))
    print(f"files with both a tool and a hand marker: {both}")
    print(f"other comment/code lines naming 'gate G5' (not counted): {len(other)} files")
    for f, v in sorted(other.items()):
        print(f"   other {f.split('/')[-1]} {v}")
    print("hand-marker files:")
    for f in sorted(hand):
        print(f"   {f.split('/')[-1]} {hand[f]}")
    if len(sys.argv) > 2:
        btool, bhand, _ = classify(sys.argv[2])
        print("new tool files:", sorted(set(tool) - set(btool)))
        print("new hand files:", sorted(set(hand) - set(bhand)))
        print("gone:", sorted((set(btool) | set(bhand)) - (set(tool) | set(hand))))


if __name__ == "__main__":
    main()
