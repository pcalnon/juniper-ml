# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f1/s/g5_account.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 probe: the G5 account from the markers, in a scratch util/ad-hoc tree.

Usage: python3 -B g5_account.py <git grep -l output (commit:path)> <tree root>
TOOL: line 1, or line 2 after a shebang, starts "# Rewritten " and names "for gate G5" and the rewrite tool.
HAND: a line in the first ten that starts "# Edited " and holds "by hand for gate G5".
Prints the counts, files holding both, TOOL counts by date prefix, every HAND file with its marker's line number, and
any file holding the tool's marker text other than as its line 1/2. Writes nothing.
"""

import collections
import re
import sys
from pathlib import Path

TOOLNAME = "home_path_literal_rewrite.py"


def main():
    files = [ln.split(":", 1)[1] for ln in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if ln.strip()]
    root = Path(sys.argv[2])
    tool, hand, both, elsewhere = [], [], [], []
    for f in files:
        lines = (root / f).read_text(encoding="utf-8", errors="replace").split("\n")
        i = 1 if lines and lines[0].startswith("#!") else 0
        is_tool = len(lines) > i and lines[i].startswith("# Rewritten ") and "for gate G5" in lines[i] and TOOLNAME in lines[i]
        hand_at = [k + 1 for k, ln in enumerate(lines[:10]) if ln.startswith("# Edited ") and "by hand for gate G5" in ln]
        if is_tool:
            tool.append(f)
        if hand_at:
            hand.append((f, hand_at))
        if is_tool and hand_at:
            both.append(f)
        if not is_tool and any(ln.startswith("# Rewritten ") and "for gate G5" in ln for ln in lines):
            elsewhere.append(f)
    print(f"files {len(files)}; TOOL {len(tool)}; HAND {len(hand)}; both {len(both)}; tool marker elsewhere {elsewhere}")
    by = collections.Counter(re.sub(r"^util/ad-hoc/(\d{4}-\d{2}-\d{2})_.*$", r"\1", f) for f in tool)
    print("TOOL by date:", dict(sorted(by.items())))
    for f, at in hand:
        print("HAND", f, "marker line", at)


if __name__ == "__main__":
    main()
