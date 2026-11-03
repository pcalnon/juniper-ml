# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24A (replay and re-derivation of round 23's generated pass, its builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p08_g5_markers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R24A probe: count G5 marker lines in a tree's util/ad-hoc/ files: the rewrite tool's ("# Rewritten
2026-10-24 for gate G5 (decision D12) by ...") and the hand edits' ("# Edited ... by hand for gate G5 ..."), within
each file's first six lines; and count archived Phase 16 lane probes (files with an archiver header naming
"Phase 16 review"), split into 2026-10-10 port probes (phase12) and Phase 16 review rounds.

Usage: python3 p08_g5_markers.py <tree root> [<tree root> ...]
"""

import re
import sys
from pathlib import Path

TOOL = re.compile(r"^# Rewritten 2026-10-24 for gate G5 \(decision D12\) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite\.py")
HAND = re.compile(r"^# Edited [0-9-]+ by hand for gate G5 \(decision D12\)")


def main():
    for root in sys.argv[1:]:
        files = sorted((Path(root) / "util/ad-hoc").rglob("*"))
        tool, hand, both = [], [], []
        archived = {"phase12": 0, "phase16": 0, "other": 0}
        for f in files:
            if not f.is_file():
                continue
            try:
                head = f.read_text(encoding="utf-8", errors="replace").split("\n")[:6]
            except OSError:
                continue
            t = any(TOOL.match(x) for x in head)
            h = any(HAND.match(x) for x in head)
            if t:
                tool.append(f.name)
            if h:
                hand.append(f.name)
            if t and h:
                both.append(f.name)
            arch = [x for x in head if x.startswith("# Archived ")]
            if arch:
                if "_phase12_" in f.name:
                    archived["phase12"] += 1
                elif "_phase16_r" in f.name:
                    archived["phase16"] += 1
                else:
                    archived["other"] += 1
        print(f"== {root}: tool markers {len(tool)}, hand markers {len(hand)}, both {len(both)}, total files {len(set(tool) | set(hand))}")
        print(f"   archived headers: {archived}, total {sum(archived.values())}")
        for name in hand:
            print(f"   hand: {name}")
        rounds = {}
        for name in tool:
            m = re.match(r"(\d{4}-\d\d-\d\d)_phase1[26]_(r\d+)", name)
            key = m.group(1) + " " + m.group(2) if m else name[:10]
            rounds[key] = rounds.get(key, 0) + 1
        print(f"   tool by date/round: {sorted(rounds.items())}")


if __name__ == "__main__":
    main()
