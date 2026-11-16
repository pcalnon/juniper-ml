# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_fb_shift_scan.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35's brief fork, rebuild on ``9645cbbc``: list every backticked line cite (``:N`` or ``:N-M``) in the brief
sources whose numbers fall where round 35's pre-launch pass shifted the ledger or h1025, with 70 characters of context
before it, so that each can be judged and moved by hand. The shifts are read from ``git diff -U0 57ab577a 9645cbbc``
(kept as ``fb_diff_U0_57ab_9645.txt``): the ledger +6 from its old ``:17764`` and +128 from its old ``:18182``; h1025 +1
from its old ``:402``. A cite of another file, or of these files at another commit, is printed too when its number is in
range, and is judged by its context. Usage, from the worktree root:
    python3 -B tmp/phase16-round35/orch/fork_briefs/fb_shift_scan.py <source> [<source> ...]
"""

import re
import sys
from pathlib import Path

CITE = re.compile(r"`:(\d+)(?:-(\d+))?`")


def ledger(n):
    return n + 128 if n >= 18182 else n + 6 if n >= 17764 else n


def h1025(n):
    return n + 1 if n >= 402 else n


for name in sys.argv[1:]:
    text = Path(name).read_text(encoding="utf-8")
    for m in CITE.finditer(text):
        a = int(m.group(1))
        b = int(m.group(2)) if m.group(2) else a
        hits = []
        if ledger(a) != a or ledger(b) != b:
            hits.append(f"ledger->:{ledger(a)}" + (f"-{ledger(b)}" if m.group(2) else ""))
        if h1025(a) != a or h1025(b) != b:
            hits.append(f"h1025->:{h1025(a)}" + (f"-{h1025(b)}" if m.group(2) else ""))
        if hits:
            line = text.count("\n", 0, m.start()) + 1
            ctx = text[max(0, m.start() - 70) : m.start()].replace("\n", " ")
            print(f"{name}:{line}: {m.group(0)} [{' | '.join(hits)}] ...{ctx}")
