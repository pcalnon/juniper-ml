# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/g5_count.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count the G5 account's markers in an extracted util/ad-hoc/ tree (Lane 16P-R32A fork, item 5).

TOOL: line 1, or line 2 after a shebang, starts "# Rewritten " and names "for gate G5" and the rewrite tool.
HAND: a line starting "# Edited <date> by hand for gate G5 (decision D12)" (anywhere; its line number printed).
Also reports any tool-marker line found beyond line 2 (a misplaced marker) and any file with both kinds.

Usage: python3 -B g5_count.py <util/ad-hoc dir at rev A> [<util/ad-hoc dir at rev B>]
"""

import re
import sys
from pathlib import Path

TOOLNAME = "2026-10-24_phase16_home_path_literal_rewrite.py"
HAND = re.compile(r"^# Edited [0-9-]+ by hand for gate G5 \(decision D12\)")


def classify(d):
    tool, hand, misplaced = {}, {}, {}
    for p in sorted(Path(d).rglob("*")):
        if not p.is_file():
            continue
        try:
            lines = p.read_text(encoding="utf-8").splitlines()
        except (UnicodeDecodeError, OSError):
            continue
        rel = str(p.relative_to(d))
        for i, ln in enumerate(lines, 1):
            if ln.startswith("# Rewritten ") and "for gate G5" in ln and TOOLNAME in ln:
                ok = i == 1 or (i == 2 and lines[0].startswith("#!"))
                (tool if ok else misplaced).setdefault(rel, []).append(i)
            if HAND.match(ln):
                hand.setdefault(rel, []).append(i)
    return tool, hand, misplaced


def main():
    a = classify(sys.argv[1])
    tool, hand, mis = a
    print(f"A: tool {len(tool)}, hand {len(hand)}, total {len(tool) + len(hand)}, misplaced tool markers {len(mis)}, both {sorted(set(tool) & set(hand))}")
    for f, v in sorted(hand.items()):
        print(f"   HAND {f} {v}")
    for f, v in sorted(mis.items()):
        print(f"   MISPLACED {f} {v}")
    multi = sorted(f for f, v in {**tool, **hand}.items() if len(v) > 1)
    print(f"   files with more than one marker line: {multi}")
    if len(sys.argv) > 2:
        btool, bhand, _ = classify(sys.argv[2])
        print(f"B: tool {len(btool)}, hand {len(bhand)}, total {len(btool) + len(bhand)}")
        print("   new tool (A - B):", sorted(set(tool) - set(btool)))
        print("   new hand (A - B):", sorted(set(hand) - set(bhand)))
        print("   gone (B - A):", sorted((set(btool) | set(bhand)) - (set(tool) | set(hand))))


if __name__ == "__main__":
    main()
