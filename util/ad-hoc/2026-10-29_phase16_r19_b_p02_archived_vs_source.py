#!/usr/bin/env python3
# Archived 2026-10-29: Phase 16 review, round 19, Lane 16P-R19B (adversarial on round 18's changes: the f039 relaunch's bar, the apply bar's reach, the canopy log's readers, f008 in a step list, the email-free reads of #2360's request, the menu, the G5 totals and the PR body draft's exception) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p02_archived_vs_source.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R19B probe 2: compare an archived lane probe with its lane source, masking marker-like strings.

Usage: p02_archived_vs_source.py <archived> <source>

Prints the archived file's leading comment lines that the source lacks (by number and length only, plus the first
60 characters with any run of capital letters of 6 or more masked), then a unified diff of the remainder with the same
masking, so no secret-scanner marker string is printed whole.
"""
import difflib
import re
import sys
from pathlib import Path

MASK = re.compile(r"[A-Z][A-Za-z-]{5,}")


def mask(s: str) -> str:
    return MASK.sub(lambda m: m.group(0)[:2] + "~" * (len(m.group(0)) - 2), s)


def main() -> int:
    arch = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
    src = Path(sys.argv[2]).read_text(encoding="utf-8").splitlines()
    # The source's first line (shebang or first header) anchors where the archived header ends.
    k = 0
    while k < len(arch) and arch[k] != src[0]:
        k += 1
    print(f"archived lines before the source's first line: {k}")
    for i in range(k):
        print(f"  header {i + 1}: len={len(arch[i])} {mask(arch[i])[:110]!r}")
    rest = arch[k:]
    d = list(difflib.unified_diff(src, rest, "source", "archived-after-header", n=0, lineterm=""))
    print(f"diff lines after the header: {len(d)}")
    for ln in d[:40]:
        print("  " + mask(ln)[:200])
    return 0


if __name__ == "__main__":
    sys.exit(main())
