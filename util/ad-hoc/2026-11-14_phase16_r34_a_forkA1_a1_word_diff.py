#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA1/a1_word_diff.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork A1 of Lane 16P-R34A: word-level diff of two text files, line by line (for the orchestrator's edits to the
fork's drafts).

usage: a1_word_diff.py <draft> <working copy>

Aligns the two files' lines, and for each changed line pair prints the words deleted and inserted with eight words of
context either side, so that each edit can be read whole.
"""
import difflib
import sys
from pathlib import Path

a = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
b = Path(sys.argv[2]).read_text(encoding="utf-8").split("\n")
sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
edits = 0
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal":
        continue
    print(f"== {tag}: draft lines {i1 + 1}-{i2} -> copy lines {j1 + 1}-{j2}")
    if tag == "replace" and i2 - i1 == j2 - j1:
        for k in range(i2 - i1):
            wa, wb = a[i1 + k].split(" "), b[j1 + k].split(" ")
            wm = difflib.SequenceMatcher(None, wa, wb, autojunk=False)
            for t, x1, x2, y1, y2 in wm.get_opcodes():
                if t == "equal":
                    continue
                edits += 1
                print(f"  line {i1 + k + 1} [{t}] at word {x1 + 1} of {len(wa)}")
                print("    before : … " + " ".join(wa[max(0, x1 - 8):x1]))
                print("    DELETED: " + (" ".join(wa[x1:x2]) or "(nothing)"))
                print("    INSERTED: " + (" ".join(wb[y1:y2]) or "(nothing)"))
                print("    after  : " + " ".join(wa[x2:x2 + 8]) + " …")
    else:
        for ln in a[i1:i2]:
            print("  - " + ln)
        for ln in b[j1:j2]:
            print("  + " + ln)
        edits += 1
print(f"{edits} edit(s); draft {len(a)} lines, copy {len(b)} lines")
