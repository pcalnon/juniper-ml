#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkW/w_banner_words.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork W of Lane 16P-R34A: word diffs of the five banner blocks of round 33's spec with the quote prefix removed
(the archived block-words tool keeps the `>` marks as words, so a reflow of a banner shows them moving).

usage: w_banner_words.py <built spec> [context words]
"""
import difflib
import sys
from pathlib import Path

ctx = int(sys.argv[2]) if len(sys.argv) > 2 else 5
out, cur = [], None
for line in Path(sys.argv[1]).read_text(encoding="utf-8").split("\n"):
    if line.startswith("@@ "):
        cur = {"head": line, "old": [], "new": [], "side": None}
        out.append(cur)
    elif cur is not None:
        if line == "<<<":
            cur["side"] = "old"
        elif line == ">>>":
            cur["side"] = "new"
        elif cur["side"]:
            cur[cur["side"]].append(line)
for k, b in enumerate(out, 1):
    if not all(ln.startswith(">") for ln in b["old"]):
        continue
    strip = lambda ls: " ".join(ln[1:].strip() for ln in ls if ln.strip()).split()
    a, c = strip(b["old"]), strip([ln for ln in b["new"] if ln.strip()])
    print(f"[{k}] {b['head'][:110]}")
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, c, autojunk=False).get_opcodes():
        if op != "equal":
            print(f"    {op}: …{' '.join(a[max(0, i1 - ctx):i1])} [-{' '.join(a[i1:i2])}-] {{+{' '.join(c[j1:j2])}+}} {' '.join(a[i2:i2 + ctx])}…")
