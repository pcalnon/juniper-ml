# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'fc_sweep_answered.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 35 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 35's lane-o archive had run.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Round 35's check fork: for an ask-sweep output, print each call's header (time, session, line) at or after a given
time and whether an answer (an ``A (line …)`` entry) follows it before the next header, with the answer's line and
time. No question or answer text is printed. Read-only. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round35/orch/fork_check/fc_sweep_answered.py <sweep output> <ISO time>
"""

import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


since = sys.argv[2]
head = None
answer = None
rows = []
for line in _p16_lines(sys.argv[1], encoding="utf-8", errors="replace"):
    if line.startswith("=== "):
        if head:
            rows.append((head, answer))
        head, answer = line.strip()[4:], None
    elif line.startswith("  A (line") and head:
        m = re.match(r"  A \(line (\d+), ([^)]+)\)", line)
        answer = f"line {m.group(1)} at {m.group(2)}" if m else "answered"
if head:
    rows.append((head, answer))
for h, a in rows:
    if h[:24] >= since:
        print(f"{h}  ->  {a or 'NO ANSWER in the kept output'}")
