# Archived 2026-11-08: Phase 16 review, round 31, The orchestrator of round 31 (its report and lane archives with their excludes, the excluded files' byte comparison, the primaries' reflogs and the sessions' activity in the windows of their moves, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 31's findings, its citation sweep by phrase class, its building of the round-31 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r31_rd_banner_file_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork of round 31's pass (re-derivation): find, in the given files' paragraphs (lines joined, as the citation sweep
joins them), each mention of a round handoff whose banner round 31's pass grows (the round-25 frozen, round-28 and
round-29 reports-in, round-29 frozen and round-30 reports-in handoffs, by role or by short name) followed within 220
characters by a backticked line cite, and print the paragraph's line range, the match and whether a "at `<sha>`"
dating follows the cite within 40 characters. Writes nothing.
    python3 -B tmp/phase16-round31/orch/fork_rd/banner_file_cites.py <file> [<file> ...]
"""

import re
import sys
from pathlib import Path

ROLE = re.compile(r"(round-25 frozen handoff|round-28 reports-in handoff|round-29 reports-in handoff|round-29 frozen handoff|"
                  r"round-30 reports-in handoff|round-30 frozen handoff|\br25f\b|\br28rp\b|\br29rp\b|\br29f\b|\br30rp\b|\br30f\b)")
CITE = re.compile(r"`:(\d+(?:-\d+)?)`")
DATED = re.compile(r"^[^`]{0,12}(?:at|there)\s*`[0-9a-f]{7,8}`")


def paragraphs(lines):
    start, buf = None, []
    for i, ln in enumerate(lines, 1):
        if ln.strip():
            if start is None:
                start = i
            buf.append(ln.strip())
        elif buf:
            yield start, i - 1, " ".join(buf)
            start, buf = None, []
    if buf:
        yield start, len(lines), " ".join(buf)


for name in sys.argv[1:]:
    lines = Path(name).read_text(encoding="utf-8").splitlines()
    for a, b, text in paragraphs(lines):
        for m in ROLE.finditer(text):
            window = text[m.end(): m.end() + 220]
            for c in CITE.finditer(window):
                after = window[c.end(): c.end() + 40]
                dated = bool(DATED.match(after))
                print(f"{Path(name).name}:{a}-{b}: {m.group(1)} -> `:{c.group(1)}` dated={dated} | {window[max(0, c.start() - 40): c.end() + 40]!r}")
