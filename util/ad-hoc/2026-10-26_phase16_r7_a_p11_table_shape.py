#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 7, Lane 16P-R7A (replay and re-derivation of round 6's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p11_table_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R7A probe: count the cells of every markdown table row against its table's header row.

A table is a run of consecutive lines whose stripped form starts with '|'. Cells are split on '|' not preceded by a
backslash (GFM splits inside code spans too, unless escaped). Reports each table's size and every row whose cell
count differs from its header's, with file and line. Also, given --before/--after pairs, reports every line the
change ADDED that is longer than 512 characters.

usage: p11_table_shape.py FILE [FILE ...] [--added BEFORE AFTER ...]
"""

import difflib
import re
import sys

SPLIT = re.compile(r"(?<!\\)\|")


def cells(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return len(SPLIT.split(s))


def tables(path):
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    out = []
    i = 0
    in_fence = False
    while i < len(lines):
        if lines[i].lstrip().startswith("```"):
            in_fence = not in_fence
            i += 1
            continue
        if not in_fence and lines[i].strip().startswith("|"):
            j = i
            while j < len(lines) and lines[j].strip().startswith("|"):
                j += 1
            out.append((i + 1, lines[i:j]))
            i = j
        else:
            i += 1
    return out


def main():
    argv = sys.argv[1:]
    added_pairs = []
    if "--added" in argv:
        k = argv.index("--added")
        rest = argv[k + 1:]
        argv = argv[:k]
        added_pairs = list(zip(rest[0::2], rest[1::2]))
    for path in argv:
        tbls = tables(path)
        bad = 0
        for start, rows in tbls:
            h = cells(rows[0])
            for off, r in enumerate(rows):
                c = cells(r)
                if c != h:
                    bad += 1
                    print(f"  MISMATCH {path.rsplit('/', 1)[-1]}:{start + off}: {c} cells vs header {h} (table at :{start})")
        print(f"{path.rsplit('/', 1)[-1]}: {len(tbls)} tables, {sum(len(r) for _, r in tbls)} rows, {bad} mismatched rows")
    for before, after in added_pairs:
        with open(before, encoding="utf-8") as fh:
            b = fh.read().split("\n")
        with open(after, encoding="utf-8") as fh:
            a = fh.read().split("\n")
        sm = difflib.SequenceMatcher(a=b, b=a, autojunk=False)
        long_added = []
        n_added = 0
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag in ("replace", "insert"):
                for j in range(j1, j2):
                    n_added += 1
                    if len(a[j]) > 512:
                        long_added.append((j + 1, len(a[j])))
        print(f"{after.rsplit('/', 1)[-1]}: {n_added} added/changed lines; over 512 chars: {long_added}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
