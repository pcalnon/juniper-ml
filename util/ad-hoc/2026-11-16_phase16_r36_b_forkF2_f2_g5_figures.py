#!/usr/bin/env python3
# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36B (adversarial on round 36's pre-launch pass and round 35's changes where they stand at b35c3e5e: the slip's paragraph, the gates clause, what was recorded and dropped, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing resume, the precedent and the budget, the recipe, the G5 account, C6 and O13, what lands next, whether round 35 got answered, and its record) (lane 'b').
# Its own probe, copied from the lane's scratch path 'forkF2/f2_g5_figures.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F2 (Lane 16P-R36B): find every statement of the G5 account's size in the five living documents, by claim class.

Joins each file's lines into paragraphs (blank-line separated; list items split at a line starting with optional
spaces and '- '), and prints, for each paragraph mentioning G5 (or the rewrite tool, or 'by hand' with 'marker'),
every figure that may be the account: an integer 100-199, a spelled count followed by 'by hand', and the words
around it.  Prints the paragraph's first line number, so a dated record can be told from living text by reading it.
Lines holding '@' are skipped.

Usage: f2_g5_figures.py <file> [<file> ...]
"""
import re
import sys

KEY = re.compile(r"G5|home_path_literal_rewrite|rewrite tool|by hand for gate|marker line")
FIG = re.compile(
    r"(?<![\d,.:`/-])(1[0-4]\d)(?![\d,.%])(?:[^.;]{0,60})|"
    r"(?:\b(?:eleven|twelve|thirteen|fourteen|nine|ten|eight|seven)\b|\b1[0-4]\b)\s+(?:by hand|hand)"
)


def paras(lines):
    cur, start = [], None
    for n, line in enumerate(lines, 1):
        if "@" in line:
            line = ""
        s = line.rstrip("\n")
        new_item = re.match(r"^\s*([-*]|\d+\.)\s", s)
        if not s.strip() or new_item:
            if cur:
                yield start, " ".join(x.strip() for x in cur)
            cur, start = ([s], n) if s.strip() else ([], None)
            continue
        if start is None:
            start = n
        cur.append(s)
    if cur:
        yield start, " ".join(x.strip() for x in cur)


def main():
    for path in sys.argv[1:]:
        with open(path, encoding="utf-8", errors="replace") as fh:
            lines = fh.readlines()
        for start, text in paras(lines):
            if not KEY.search(text):
                continue
            hits = []
            for m in FIG.finditer(text):
                lo = max(0, m.start() - 70)
                hits.append(text[lo:m.end() + 10].replace("\n", " "))
            if hits:
                print(f"{path.rsplit('/', 1)[-1]}:{start}")
                for h in hits:
                    print(f"    ... {h}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
