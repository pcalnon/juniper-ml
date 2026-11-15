# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_brief_checks.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34 (orchestrator; round 33's tool, its brief names and round words moved by hand by a fork of the session
that runs round 34): before the launch, check round 34's three briefs line by line: every line over 118 characters
(with its length and whether it is a single code span with its list indent, which no wrap can break), every line with
an odd count of backticks (a code span split across two lines), any line over 512, and any placeholder (``@@``) left.
Prints one line per hit and a total per brief. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_brief_checks.py
"""

import re
from pathlib import Path

D = Path("reports/e2e-canopy-2026-09-02/drafts")
SPAN_ONLY = re.compile(r"^ *(\S+ )?`[^`]+`[,.;:)]*$")
for name in ("lane16PR34_common_brief.md", "lane16PR34A_phase16_port_brief.md", "lane16PR34B_phase16_port_brief.md"):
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
