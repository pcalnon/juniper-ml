#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27B (adversarial on round 26's changes: C6 and O13, the archive record's Round 25 corrections, the gate scripts' hand archive, #2360's fetch before merge-tree, a stopped leg's .sha time, the bar's f008 step, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q11_claim_sweep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27B probe: search the freeze's living documents, their paragraphs joined, for
statements about O13's pulls: who may pull a primary (ruled or open), the unattributed pulls and
how many, and the open parts called ruled. Reads files extracted from git objects into a
directory (never the working tree). Prints file, starting line and a window around each hit.

Usage: q11_claim_sweep.py <extract-dir> [<file> ...]
"""
import re
import sys
from pathlib import Path

PATTERNS = {
    "who-pull": re.compile(r"\bwho\b[^.;]{0,60}?\bpull", re.I),
    "pull-primar": re.compile(r"\bpull\w*\b[^.;]{0,40}?\bprimar", re.I),
    "unattrib": re.compile(r"unattributed|no actor|no recorded actor|not theirs|not his", re.I),
    "two-pulls": re.compile(r"\b(two|both|2)\b[^.;]{0,50}?\bpulls?\b", re.I),
    "ruled-pull": re.compile(r"\bruled\b[^.;]{0,80}?\bpull|\bpull[^.;]{0,80}?\bruled\b", re.I),
    "canopy-primary": re.compile(r"canopy primary", re.I),
    "restart-ruled": re.compile(r"(restart|leave|menu)[^.;]{0,60}?\b(ruled|answered|chose|decided)\b", re.I),
}


def paragraphs(text):
    lines = text.split("\n")
    start = 0
    buf = []
    for i, line in enumerate(lines, 1):
        if line.strip() == "" or re.match(r"^\s*([-*]|\d+\.)\s", line) or line.startswith("#") or line.startswith(">") and not buf:
            if buf:
                yield start, " ".join(s.strip() for s in buf)
            buf = [line] if line.strip() else []
            start = i
        else:
            if not buf:
                start = i
            buf.append(line)
    if buf:
        yield start, " ".join(s.strip() for s in buf)


def main():
    root = Path(sys.argv[1])
    files = sys.argv[2:]
    for name in files:
        p = root / name
        text = p.read_text(encoding="utf-8")
        for start, para in paragraphs(text):
            for key, rx in PATTERNS.items():
                for m in rx.finditer(para):
                    lo = max(0, m.start() - 140)
                    hi = min(len(para), m.end() + 160)
                    print(f"{name}:{start} [{key}] …{para[lo:hi]}…")


if __name__ == "__main__":
    main()
