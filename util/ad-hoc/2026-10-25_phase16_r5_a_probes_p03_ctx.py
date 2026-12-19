#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 5, Lane 16P-R5A (replay and re-derivation of round 4's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p03_ctx.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print each occurrence of each token in a file with surrounding characters.

Usage: p03_ctx.py FILE WIDTH TOKEN [TOKEN ...]
"""
import sys
from pathlib import Path


def main():
    text = Path(sys.argv[1]).read_text(encoding="utf-8")
    width = int(sys.argv[2])
    for tok in sys.argv[3:]:
        start = 0
        n = 0
        while True:
            i = text.find(tok, start)
            if i < 0:
                break
            n += 1
            line_no = text.count("\n", 0, i) + 1
            a, b = max(0, i - width), min(len(text), i + len(tok) + width)
            snippet = text[a:b].replace("\n", " ⏎ ")
            print(f"[{tok} #{n} line {line_no}] …{snippet}…")
            start = i + len(tok)
        if n == 0:
            print(f"[{tok}] NOT FOUND")
        print()


if __name__ == "__main__":
    main()
