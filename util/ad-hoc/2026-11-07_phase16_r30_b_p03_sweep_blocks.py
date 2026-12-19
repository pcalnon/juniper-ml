#!/usr/bin/env python3
# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30B (adversarial on round 29's changes: O13 and h1025's step 7 with v1.15.13 merged, canopy#788 and the pulls, item 37, the records as corrected, the one-off and the archive record, the banners and r29f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p03_sweep_blocks.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Summarise an ask-sweep output file without printing question or answer text.

For each '=== <ts> session <id> (...) line <n>' block, prints the header's timestamp,
session, line, the answer's line/time if present, and booleans for some words.
Usage: p03_sweep_blocks.py FILE [FILE ...]
"""
import re
import sys

HDR = re.compile(r"^=== (\S+) session (\S+) \((.*)\) line (\d+)")
ANS = re.compile(r"^  A \(line (\d+), (\S+)\):")
WORDS = ["pull", "primar", "trio", "legs", "leg's", "menu", "driver", "canopy", "o13", "phase 16", "2360", "undated"]

for path in sys.argv[1:]:
    print(f"##### {path}")
    blocks = []
    cur = None
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = HDR.match(line)
            if m:
                cur = {"ts": m.group(1), "sess": m.group(2), "proj": m.group(3)[-24:], "line": m.group(4), "ans": None, "text": ""}
                blocks.append(cur)
                continue
            if cur is None:
                continue
            a = ANS.match(line)
            if a:
                cur["ans"] = (a.group(1), a.group(2))
            cur["text"] += line.lower()
    for b in blocks:
        flags = ",".join(w for w in WORDS if w in b["text"])
        ans = f"A L{b['ans'][0]} {b['ans'][1]}" if b["ans"] else "A none"
        print(f"{b['ts']} {b['sess']} L{b['line']} [{b['proj']}] {ans} words={flags}")
    print("blocks:", len(blocks))
