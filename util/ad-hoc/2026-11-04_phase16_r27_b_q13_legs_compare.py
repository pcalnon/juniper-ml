#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27B (adversarial on round 26's changes: C6 and O13, the archive record's Round 25 corrections, the gate scripts' hand archive, #2360's fetch before merge-tree, a stopped leg's .sha time, the bar's f008 step, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q13_legs_compare.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27B probe: compare item 29's restarted-leg sentence in the ledger with h1025's Legs
bullet, whitespace normalised, from 'a service leg' / 'A service leg' to 'After a stop' / 'Before item 35'.
Reads files extracted from git objects. Prints the two normalised spans' word-level differences.
Usage: q13_legs_compare.py <ledger.md> <h1025.md>
"""
import difflib
import re
import sys
from pathlib import Path


def norm(text):
    text = re.sub(r"\s*\n\s*", " ", text)
    return re.sub(r"\s+", " ", text)


def span(text, start_pat, end_pat):
    t = norm(text)
    m = re.search(start_pat, t)
    if not m:
        return ""
    e = re.search(end_pat, t[m.start():])
    return t[m.start(): m.start() + (e.start() if e else 3000)]


def main():
    led = Path(sys.argv[1]).read_text(encoding="utf-8")
    h = Path(sys.argv[2]).read_text(encoding="utf-8")
    a = span(led, r"[Aa] service leg's log, written continuously", r"Before item 35 uses a leg")
    b = span(h, r"[Aa] service leg's log, written continuously", r"After a stop, check")
    print("ledger span words:", len(a.split()), "| h1025 span words:", len(b.split()))
    sm = difflib.SequenceMatcher(a=a.split(), b=b.split(), autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != "equal":
            print(f"{tag}: ledger[{' '.join(a.split()[i1:i2])}] h1025[{' '.join(b.split()[j1:j2])}]")


if __name__ == "__main__":
    main()
