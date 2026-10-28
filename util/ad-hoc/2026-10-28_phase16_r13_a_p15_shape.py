#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13A (replay and re-derivation of round 12's pass, records, probes, the G5 tool's ast change and p06's fix) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p15_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13A probe 15: shape of the 8 files the pass touches, at cc2bd0ba (want/) and 4dcd0cd7 (from r4d_8.tar).

1. Tables: every run of lines starting with ``|``; each row's cell count (unescaped pipes, as GFM splits cells, code
   spans included) against the header row's. Mismatches at cc2bd0ba, marked new if absent at 4dcd0cd7 (by text).
2. Lines the pass added (difflib on each file's lines, 4dcd0cd7 -> cc2bd0ba): any over 512 characters; any over 120
   outside fenced code blocks and tables ("prose"); and each file's own widest pre-existing line, for its wrap width.
"""

import difflib
import re
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(tar):
    with tarfile.open(HERE / tar) as tf:
        return {m.name: tf.extractfile(m).read().decode("utf-8") for m in tf.getmembers() if m.isfile()}


old, new = load("r4d_8.tar"), load("cc2_8.tar")


def cells(row):
    s = row.strip()
    n = len(re.findall(r"(?<!\\)\|", s))
    return n - 1 if s.startswith("|") and s.endswith("|") else n + 1


def tables(text):
    lines = text.splitlines()
    out, i, fence = [], 0, False
    while i < len(lines):
        if lines[i].lstrip().startswith("```"):
            fence = not fence
            i += 1
            continue
        if not fence and lines[i].lstrip().startswith("|"):
            j = i
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                j += 1
            out.append((i + 1, lines[i:j]))
            i = j
        else:
            i += 1
    return out


def mismatches(text):
    res, ntab = [], 0
    for start, rows in tables(text):
        ntab += 1
        h = cells(rows[0])
        for k, r in enumerate(rows[1:], 1):
            if cells(r) != h:
                res.append((start + k, h, cells(r), r[:90]))
    return ntab, res


def prose_flags(text):
    flags, fence = [], False
    for ln in text.splitlines():
        if ln.lstrip().startswith("```"):
            fence = not fence
            flags.append("fence")
            continue
        flags.append("code" if fence else ("table" if ln.lstrip().startswith("|") else "prose"))
    return flags


tot_tables = 0
for f in sorted(new):
    ntab, mm = mismatches(new[f])
    _ot, mm_old = mismatches(old[f])
    old_rows = {r for *_x, r in mm_old}
    tot_tables += ntab
    short = f.split("/")[-1][:58]
    newmm = [m for m in mm if m[3] not in old_rows]
    print(f"{short:58} tables {ntab:3d}  mismatched rows {len(mm)} (new {len(newmm)}) {[(m[0], m[1], m[2]) for m in mm][:4]}")
    a, b = old[f].splitlines(), new[f].splitlines()
    fl = prose_flags(new[f])
    added = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag in ("replace", "insert"):
            added.extend(range(j1, j2))
    over512 = [(j + 1, len(b[j])) for j in added if len(b[j]) > 512]
    over120 = [(j + 1, len(b[j])) for j in added if len(b[j]) > 120 and fl[j] == "prose"]
    width_old = max((len(x) for k, x in enumerate(a) if prose_flags(old[f])[k] == "prose"), default=0)
    longest_added = max((len(b[j]) for j in added), default=0)
    print(f"   added lines {len(added)}, longest {longest_added}; over 512: {over512}; over 120 in prose: {over120}; file's widest prose line before: {width_old}")
print("tables in the 8 files:", tot_tables)
