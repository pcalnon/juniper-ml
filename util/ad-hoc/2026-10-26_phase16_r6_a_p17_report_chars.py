#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 6, Lane 16P-R6A (replay and re-derivation of round 5's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p17_report_chars.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R6A probe 17: character counts of each lane's verbatim text in a consensus report archive.

Usage: p17_report_chars.py <archive.md>
A lane section starts at a '## Lane ' heading; its text runs from the line after the '*agent ... chars*' line
(skipping one blank line) to the line before the next '\n---\n' separator. Prints the recorded and measured counts
for a few boundary conventions.
"""
import re
import sys
from pathlib import Path


def main() -> int:
    text = Path(sys.argv[1]).read_text(encoding="utf-8")
    for m in re.finditer(r"^## (Lane [^\n]+)\n\n\*agent [^\n]*· (\d+) chars\*\n", text, re.M):
        start = m.end()
        end = text.find("\n---\n", start)
        body = text[start:end]
        rec = int(m.group(2))
        cands = {"raw": len(body), "strip": len(body.strip()), "lstrip1": len(body[1:]) if body.startswith("\n") else len(body)}
        print(f"{m.group(1)[:40]}: recorded={rec} measured={cands}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
