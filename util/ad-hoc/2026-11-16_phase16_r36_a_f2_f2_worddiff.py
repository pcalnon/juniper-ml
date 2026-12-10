# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f2/f2_worddiff.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F2 of Lane 16P-R36A (round 36): word-level diff of two text files.

Splits each file into whitespace-separated tokens (keeping a token per newline so paragraphs show), aligns them with
difflib, and prints each changed span as ``- old`` / ``+ new`` with a few words of context on either side, numbered.
Read-only. Usage: python3 -B f2_worddiff.py <a> <b> [context words, default 8]
"""

import difflib
import re
import sys
from pathlib import Path


def toks(path):
    text = Path(path).read_text(encoding="utf-8")
    return re.findall(r"\n|[^\s]+", text)


def show(seq):
    return " ".join("⏎" if t == "\n" else t for t in seq)


def main():
    a, b = toks(sys.argv[1]), toks(sys.argv[2])
    ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    n = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        n += 1
        print(f"[{n}] {tag} a[{i1}:{i2}] b[{j1}:{j2}]")
        print(f"    ctx: ...{show(a[max(0, i1 - ctx):i1])}")
        if i2 > i1:
            print(f"    - {show(a[i1:i2])}")
        if j2 > j1:
            print(f"    + {show(b[j1:j2])}")
        print(f"    ctx: {show(a[i2:i2 + ctx])}...")
    print(f"{n} change(s); {len(a)} -> {len(b)} tokens")


if __name__ == "__main__":
    main()
