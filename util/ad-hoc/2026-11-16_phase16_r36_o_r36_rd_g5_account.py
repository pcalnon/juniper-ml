# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_rd_g5_account.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 36's drafting fork: the G5 account from the markers in the working tree's util/ad-hoc/*.py (tracked and
untracked alike), by Lane 16P-R36A's fork F1's rule (its archived ``g5_account.py``): TOOL when line 1, or line 2 after a
shebang, starts "# Rewritten " and names "for gate G5" and the rewrite tool; HAND when a line among the first ten starts
"# Edited " and holds "by hand for gate G5". Prints the counts, the files holding both, and the TOOL and HAND counts by
the file name's round (``_phase16_r<N>_``). Read-only. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/orch/fork_rd/rd_g5_account.py
"""

import re
from collections import Counter
from pathlib import Path

TOOL_NAME = "2026-10-24_phase16_home_path_literal_rewrite.py"
tool, hand, both = [], [], []
for f in sorted(Path("util/ad-hoc").glob("*.py")):
    lines = f.read_text(encoding="utf-8", errors="replace").splitlines()[:10]
    first = lines[1] if lines and lines[0].startswith("#!") and len(lines) > 1 else (lines[0] if lines else "")
    is_tool = first.startswith("# Rewritten ") and "for gate G5" in first and TOOL_NAME in first
    is_hand = any(ln.startswith("# Edited ") and "by hand for gate G5" in ln for ln in lines)
    if is_tool:
        tool.append(f.name)
    if is_hand:
        hand.append(f.name)
    if is_tool and is_hand:
        both.append(f.name)


def by_round(names):
    c = Counter()
    for n in names:
        m = re.search(r"_phase16_r(\d+)_", n)
        c[m.group(1) if m else "other"] += 1
    return dict(sorted(c.items(), key=lambda kv: (len(kv[0]), kv[0])))


print(f"TOOL {len(tool)}  HAND {len(hand)}  both {len(both)}  account {len(tool) + len(hand) - len(both)}")
print("TOOL by round:", by_round(tool))
print("HAND by round:", by_round(hand))
print("round-36 TOOL files:", [n for n in tool if "_phase16_r36_" in n])
