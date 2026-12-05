#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 28, Lane 16P-R28B (adversarial on round 27's changes: O13 and C6 with the owner's answer of 2026-11-06, round 26's record as corrected, item 29's .sha time, the G5 account at 97, the banners, the records, the pre-freeze HEAD move and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p04_item29_words.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R28B probe p04: compare, word by word, a span of item 29's Legs text in the ledger and in h1025.

The span runs from an anchor phrase to an end phrase in each file, with the paragraph joined and the markdown
list indentation dropped. Prints the word-level differences (difflib opcodes) and both spans' word counts.

Usage: python3 -I p04_item29_words.py <ledger.md> <h1025.md> <start-phrase> <end-phrase>
"""
import difflib
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()



def span(path, start, end):
    text = _p16_read(path, encoding="utf-8")
    i = text.find(start)
    if i < 0:
        return None, -1
    j = text.find(end, i)
    if j < 0:
        return None, -1
    chunk = text[i:j + len(end)]
    line = text.count("\n", 0, i) + 1
    return " ".join(chunk.split()), line


def main():
    a_path, b_path, start, end = sys.argv[1:5]
    a, la = span(a_path, start, end)
    b, lb = span(b_path, start, end)
    if a is None or b is None:
        print("anchor not found", a is None, b is None)
        return
    print(f"ledger from line {la}: {len(a.split())} words; h1025 from line {lb}: {len(b.split())} words")
    aw, bw = a.split(), b.split()
    sm = difflib.SequenceMatcher(a=aw, b=bw, autojunk=False)
    n = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        n += 1
        ctx_a = " ".join(aw[max(0, i1 - 6):i1])
        print(f"  {tag}: ledger[{' '.join(aw[i1:i2])}] h1025[{' '.join(bw[j1:j2])}]  after: ...{ctx_a}")
    print("differences:", n)


if __name__ == "__main__":
    main()
