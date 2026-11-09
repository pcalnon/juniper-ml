#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_qg5/call_detail.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R33B fork probe: for the calls of a kept ask-sweep output whose header starts with a given timestamp
prefix, print the header, each question's header tag, whether given substrings occur in the call's text, and the
answer line's number and time (not its text).

Usage: python3 call_detail.py <sweep.txt> <timestamp-prefix> [substring ...]
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


path, prefix = sys.argv[1:3]
subs = sys.argv[3:]
blocks = []
for raw in _p16_lines(path, encoding="utf-8", errors="replace"):
    line = raw.rstrip("\n")
    if line.startswith("=== "):
        blocks.append([line])
    elif blocks:
        blocks[-1].append(line)
for b in blocks:
    if not b[0][4:].startswith(prefix):
        continue
    print(b[0][:120])
    text = "\n".join(b)
    for ln in b[1:]:
        if ln.startswith("  Q["):
            print("   Q tag:", ln[4:ln.index("]")])
        elif ln.startswith("  A ("):
            m = re.match(r"  A \(line (\d+), (\S+)\)", ln)
            print("   A at line", m.group(1) if m else "?", "time", m.group(2) if m else "?")
        elif ln.startswith("  A:"):
            print("  ", ln.strip())
    for s in subs:
        print(f"   contains {s!r}: {s.lower() in text.lower()}")
