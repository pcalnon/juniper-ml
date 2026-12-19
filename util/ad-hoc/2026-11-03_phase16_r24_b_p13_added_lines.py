#!/usr/bin/env python3
# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24B (adversarial on round 23's changes: the demo legs' copies and their keeping, the legs' control stream and its REST fallback, O13's citing files and seconds, round 22's corrected record, the outputs rule's report logs, #2360's third conflict, the banners, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p13_added_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R24B p13: from a unified diff (git diff -U0 output file), list added lines per file with their width, and
flag lines over a width (default 118) or with an odd backtick count. Prints file, new line number, width."""

import re
import sys
from pathlib import Path


def main():
    diff = Path(sys.argv[1]).read_text(errors="replace").splitlines()
    width = int(sys.argv[2]) if len(sys.argv) > 2 else 118
    cur, n = None, 0
    added = 0
    for ln in diff:
        if ln.startswith("+++ b/"):
            cur = ln[6:]
            continue
        m = re.match(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@", ln)
        if m:
            n = int(m.group(1))
            continue
        if ln.startswith("+") and not ln.startswith("+++"):
            text = ln[1:]
            added += 1
            flags = []
            if len(text) > width:
                flags.append(f"width {len(text)}")
            if text.count("`") % 2:
                flags.append("odd backticks")
            if flags and cur and not cur.startswith("util/") and "consensus/" not in cur and "drafts/lane" not in cur:
                print(f"{cur}:{n}: {', '.join(flags)}: {text[:100]}")
            n += 1
        elif ln.startswith("-") and not ln.startswith("---"):
            pass
        elif not ln.startswith("\\"):
            n += 1
    print(f"added lines: {added}")


if __name__ == "__main__":
    main()
