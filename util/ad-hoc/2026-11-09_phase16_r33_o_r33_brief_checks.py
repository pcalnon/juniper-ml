# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_brief_checks.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 33 (orchestrator; round 32's tool, its brief names and round words moved by hand): before the launch, check round 33's three briefs line by line: every line over 118
characters (with its length and whether it is a single code span with its list indent, which no wrap can break),
every line with an odd count of backticks (a code span split across two lines), any line over 512, and any
placeholder (``@@``) left. Prints one line per hit and a total per brief. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round33/o/r33_brief_checks.py
"""

import re
from pathlib import Path

D = Path("reports/e2e-canopy-2026-09-02/drafts")
SPAN_ONLY = re.compile(r"^ *(\S+ )?`[^`]+`[,.;:)]*$")
for name in ("lane16PR33_common_brief.md", "lane16PR33A_phase16_port_brief.md", "lane16PR33B_phase16_port_brief.md"):
    lines = (D / name).read_text(encoding="utf-8").split("\n")
    over, odd, huge, ph = [], [], [], []
    for n, ln in enumerate(lines, 1):
        if len(ln) > 118:
            over.append((n, len(ln), bool(SPAN_ONLY.match(ln))))
        if ln.count("`") % 2:
            odd.append(n)
        if len(ln) > 512:
            huge.append(n)
        if "@@" in ln:
            ph.append(n)
    for n, size, span in over:
        print(f"{name} :{n} over 118: {size}{' (one code span)' if span else ''}")
    for n in odd:
        print(f"{name} :{n} odd backticks")
    print(f"{name}: {len(lines)} lines; over 118: {len(over)}; odd backticks: {len(odd)}; over 512: {len(huge)}; placeholders: {len(ph)}")
