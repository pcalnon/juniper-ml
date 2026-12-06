#!/usr/bin/env python3
# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24B (adversarial on round 23's changes: the demo legs' copies and their keeping, the legs' control stream and its REST fallback, O13's citing files and seconds, round 22's corrected record, the outputs rule's report logs, #2360's third conflict, the banners, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p11_compare_spans.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R24B p11: extract, from two markdown files with paragraphs joined, the text between a start phrase and an
end phrase (first occurrence after the start), normalise whitespace, and print a word-level diff of the two spans.
Usage: p11_compare_spans.py <fileA> <fileB> <start phrase> <end phrase>"""

import difflib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from p08_para_sweep import paragraphs  # noqa: E402


def span(path, start, end):
    text = " ".join(p for _, p in paragraphs(Path(path).read_text(errors="replace")))
    i = text.find(start)
    if i < 0:
        return None
    j = text.find(end, i + len(start))
    if j < 0:
        return None
    return " ".join(text[i: j + len(end)].split())


def main():
    a = span(sys.argv[1], sys.argv[3], sys.argv[4])
    b = span(sys.argv[2], sys.argv[3], sys.argv[4])
    if a is None or b is None:
        print("span not found:", a is None, b is None)
        return
    print(f"A words={len(a.split())} B words={len(b.split())} equal={a == b}")
    for op in difflib.ndiff(a.split(), b.split()):
        if op[0] in "+-":
            print(op)


if __name__ == "__main__":
    main()
