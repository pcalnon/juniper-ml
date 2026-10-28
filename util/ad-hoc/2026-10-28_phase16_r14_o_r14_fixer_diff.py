# Archived 2026-10-28: Phase 16 review, round 14, The orchestrator of round 14 (its reads: the round-13 pass's substitutions by section, the excluded files no listing recognises by blob id, the CodeQL fixer's edits, G5 and G-TMP on named files, and the util/ad-hoc census of the E2E run directory's defaults) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r14_fixer_diff.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Show what differs between each archived round-14 probe and its lane source, below the archiver's header: the CodeQL
fixer's and the G5 rewrite's edits, if any.

Usage: python3 r14_fixer_diff.py <util/ad-hoc dir> <scratch dir>
"""

import difflib
import re
import sys
from pathlib import Path

LANES = {"a": "lane16PR14A", "b": "lane16PR14B"}


def main():
    adhoc, scratch = Path(sys.argv[1]), Path(sys.argv[2])
    changed = 0
    files = sorted(adhoc.glob("2026-10-28_phase16_r14_[ab]_*.py"))
    for f in files:
        m = re.match(r"2026-10-28_phase16_r14_([ab])_(.+)$", f.name)
        src = scratch / LANES[m.group(1)] / m.group(2)
        arch = f.read_text(encoding="utf-8").splitlines()
        body = arch[4:]
        orig = src.read_text(encoding="utf-8").splitlines()
        if orig and orig[0].startswith("#!"):
            orig = orig[1:]
        if body == orig:
            continue
        changed += 1
        print(f"== {f.name}")
        for line in difflib.unified_diff(orig, body, lineterm="", n=0):
            if not line.startswith(("---", "+++")):
                print("   " + line[:160])
    print(f"{len(files)} archived, {changed} differ from their source below the header")


if __name__ == "__main__":
    main()
