#!/usr/bin/env python3
# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36B (adversarial on round 36's pre-launch pass and round 35's changes where they stand at b35c3e5e: the slip's paragraph, the gates clause, what was recorded and dropped, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing resume, the precedent and the budget, the recipe, the G5 account, C6 and O13, what lands next, whether round 35 got answered, and its record) (lane 'b').
# Its own probe, copied from the lane's scratch path 'forkF1/f1_wdiff.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 of Lane 16P-R36B: word-level diff of a dumped substitution's old and new texts (subs/NN_old.txt,
subs/NN_new.txt), whitespace-insensitive, printing [-removed-] and {+added+} runs with a little context.

Usage: f1_wdiff.py NN [NN ...]
"""
import difflib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def toks(t):
    t = re.sub(r"\n> ?", "\n", t)  # banner quote marks out of the way
    return t.split()


def show(nn):
    old = (HERE / "subs" / f"{nn}_old.txt").read_text(encoding="utf-8")
    new = (HERE / "subs" / f"{nn}_new.txt").read_text(encoding="utf-8")
    a, b = toks(old), toks(new)
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    out = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            seg = a[i1:i2]
            if len(seg) > 16:
                out.append(" ".join(seg[:6]) + " ... " + " ".join(seg[-6:]))
            else:
                out.append(" ".join(seg))
        else:
            if i2 > i1:
                out.append("[-" + " ".join(a[i1:i2]) + "-]")
            if j2 > j1:
                out.append("{+" + " ".join(b[j1:j2]) + "+}")
    print(f"=== block {nn}")
    print(" ".join(out))


def main():
    for nn in sys.argv[1:]:
        show(f"{int(nn):02d}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
