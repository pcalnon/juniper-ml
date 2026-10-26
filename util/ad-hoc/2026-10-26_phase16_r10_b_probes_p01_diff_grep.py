# Archived 2026-10-26: Phase 16 review, round 10, Lane 16P-R10B (adversarial on round 9's changes: the leg restart, what ends the /tmp writes, the reaper check, the G-TMP landing step and O13) (lane 'b').
# Its own probe, copied from the lane's scratch path 'probes/p01_diff_grep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Grep a full-tree diff (taken from the empty tree) for a regex, reporting path:line on the new side.

Usage: python3 -I p01_diff_grep.py <diff-file> <regex> [--exclude-tests]
Prints "<path>:<line>: <text>" for each added line that matches, the text cut at 200 characters.
Lane 16P-R10B, round 10 of Phase 16's review.
"""

import re
import sys


def main():
    diff_path, pattern = sys.argv[1], sys.argv[2]
    exclude_tests = "--exclude-tests" in sys.argv[3:]
    rx = re.compile(pattern)
    cur = None
    line_no = 0
    hits = 0
    with open(diff_path, encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            if raw.startswith("+++ "):
                cur = raw[4:].strip()
                if cur.startswith("b/"):
                    cur = cur[2:]
                continue
            if raw.startswith("@@"):
                m = re.search(r"\+(\d+)", raw)
                line_no = int(m.group(1)) - 1 if m else 0
                continue
            if raw.startswith("+") and cur:
                line_no += 1
                if exclude_tests and ("/tests/" in cur or cur.startswith("tests/") or "/test_" in cur):
                    continue
                text = raw[1:].rstrip("\n")
                if rx.search(text):
                    hits += 1
                    print(f"{cur}:{line_no}: {text.strip()[:200]}")
    print(f"--- {hits} hit(s)")


if __name__ == "__main__":
    main()
