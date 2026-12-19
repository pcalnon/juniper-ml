#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkD2/word_diff.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork D2 of Lane 16P-R34A: a word-level diff of two text files whose lines are whole paragraphs.

Lines are paired by difflib over whole lines; each replaced line pair is then compared word by word, and every
changed span is printed with <ctx> words of context before and after: `[-old words-]` and `{+new words+}`.
Inserted or deleted whole lines are printed whole (cut to <cut> characters).

usage: word_diff.py <old file> <new file> [<ctx words, default 8>] [<cut, default 1500>]
"""
import difflib
import sys
from pathlib import Path

old_p, new_p = sys.argv[1], sys.argv[2]
ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 8
cut = int(sys.argv[4]) if len(sys.argv) > 4 else 1500
a = Path(old_p).read_text(encoding="utf-8").split("\n")
b = Path(new_p).read_text(encoding="utf-8").split("\n")
sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
n_hunks = 0
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal":
        continue
    olds, news = a[i1:i2], b[j1:j2]
    if tag == "replace" and len(olds) == len(news):
        for k, (o, n) in enumerate(zip(olds, news)):
            ow, nw = o.split(" "), n.split(" ")
            wm = difflib.SequenceMatcher(a=ow, b=nw, autojunk=False)
            for t, a1, a2, b1, b2 in wm.get_opcodes():
                if t == "equal":
                    continue
                n_hunks += 1
                before = " ".join(ow[max(0, a1 - ctx):a1])
                after = " ".join(ow[a2:a2 + ctx])
                print(f"--- hunk {n_hunks}: old line {i1 + k + 1} words {a1}-{a2} -> new line {j1 + k + 1} words {b1}-{b2} ({t}; -{a2 - a1} +{b2 - b1} words)")
                print(f"    … {before} [-{' '.join(ow[a1:a2])}-] {{+{' '.join(nw[b1:b2])}+}} {after} …"[:cut])
    else:
        n_hunks += 1
        print(f"--- hunk {n_hunks}: {tag} old lines {i1 + 1}-{i2} -> new lines {j1 + 1}-{j2}")
        for o in olds:
            print(f"    - {o[:cut]}")
        for n in news:
            print(f"    + {n[:cut]}")
print(f"# {n_hunks} word-level hunks; old {len(a)} lines, new {len(b)} lines")
