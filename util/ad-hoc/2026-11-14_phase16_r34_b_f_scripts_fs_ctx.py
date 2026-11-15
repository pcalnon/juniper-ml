#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_scripts/fs_ctx.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34B, fork f_scripts: print each match of a regular expression in a file with context.

usage: fs_ctx.py <regex> <chars before> <chars after> <file> [<file> ...]
Prints file:line and the match with up to N characters either side (same line only).
"""
import re
import sys


def main() -> int:
    rx = re.compile(sys.argv[1])
    before, after = int(sys.argv[2]), int(sys.argv[3])
    for path in sys.argv[4:]:
        with open(path, encoding="utf-8") as fh:
            for n, line in enumerate(fh, 1):
                line = line.rstrip("\n")
                for m in rx.finditer(line):
                    lo = max(0, m.start() - before)
                    hi = min(len(line), m.end() + after)
                    print(f"{path.split('/')[-1]}:{n}: {'…' if lo else ''}{line[lo:hi]}{'…' if hi < len(line) else ''}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
