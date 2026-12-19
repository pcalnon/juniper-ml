#!/usr/bin/env python3
# Archived 2026-10-30: Phase 16 review, round 20, Lane 16P-R20B (adversarial on round 19's changes, and on what the trio's stop and main's move make of the artifact: the f039 relaunch's bar, revert with apply, the census's screenshots and TMPDIR, the reads of #2360's request and the re-arm, option 3's precondition, the G5 account, the banners and the citations by section) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p01_word_changes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R20B probe p01: token-level changes between two extracted file versions.

Usage: p01_word_changes.py OLD NEW
Prints each replaced / inserted / deleted run of whitespace-separated tokens, with the
NEW file's line number where the change begins. Reads only the two files given.
"""
import difflib
import sys


def tokens_with_lines(path):
    toks = []
    with open(path, encoding="utf-8") as fh:
        for ln, line in enumerate(fh, 1):
            for t in line.split():
                toks.append((t, ln))
    return toks


def main():
    old = tokens_with_lines(sys.argv[1])
    new = tokens_with_lines(sys.argv[2])
    a = [t for t, _ in old]
    b = [t for t, _ in new]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    n = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        n += 1
        new_line = new[j1][1] if j1 < len(new) else (new[-1][1] if new else 0)
        old_line = old[i1][1] if i1 < len(old) else (old[-1][1] if old else 0)
        print(f"--- change {n}: {tag} old:{old_line} new:{new_line}")
        if i2 > i1:
            print("  - " + " ".join(a[i1:i2]))
        if j2 > j1:
            print("  + " + " ".join(b[j1:j2]))
    print(f"TOTAL changes: {n}")


if __name__ == "__main__":
    main()
