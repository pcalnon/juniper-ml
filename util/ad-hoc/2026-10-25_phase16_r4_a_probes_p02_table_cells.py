# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4A (replay and re-derivation of round 3's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p02_table_cells.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4A probe p02: count the cells in every row of each markdown table in the 58 pass targets, at the base
(5b6fdb57) and after the pass (45f3281f), and report every table row whose cell count differs from its header's.

A cell boundary is an unescaped '|' outside a backtick code span. Rows are lines starting with '|'.
Only tables that changed between the two trees are reported in full; for the rest, the count of mismatched rows is
compared, so a mismatch the pass introduced stands out from one that was already there.
"""
from pathlib import Path

LANE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR4A")
BASE = LANE / "replay" / "base"
AFTER = LANE / "replay" / "expected"


def cells(line):
    out, cur, in_code, ticks, i = [], [], False, 0, 0
    s = line.rstrip("\n")
    while i < len(s):
        c = s[i]
        if c == "`":
            j = i
            while j < len(s) and s[j] == "`":
                j += 1
            run = j - i
            if not in_code:
                in_code, ticks = True, run
            elif run == ticks:
                in_code = False
            cur.append(s[i:j])
            i = j
            continue
        if c == "\\" and i + 1 < len(s):
            cur.append(s[i:i + 2])
            i += 2
            continue
        if c == "|" and not in_code:
            out.append("".join(cur))
            cur = []
        else:
            cur.append(c)
        i += 1
    out.append("".join(cur))
    # a row '| a | b |' splits to ['', ' a ', ' b ', '']
    if out and out[0].strip() == "":
        out = out[1:]
    if out and out[-1].strip() == "":
        out = out[:-1]
    return out


def tables(text):
    lines = text.split("\n")
    res, cur = [], []
    for n, ln in enumerate(lines, 1):
        if ln.startswith("|"):
            cur.append((n, ln))
        else:
            if cur:
                res.append(cur)
            cur = []
    if cur:
        res.append(cur)
    return res


def mismatches(text):
    bad = []
    for t in tables(text):
        if len(t) < 2:
            continue
        width = len(cells(t[0][1]))
        for n, ln in t:
            k = len(cells(ln))
            if k != width:
                bad.append((n, width, k, ln[:110]))
    return bad


for p in sorted(AFTER.rglob("*.md")):
    rel = p.relative_to(AFTER)
    a = mismatches((BASE / rel).read_text(encoding="utf-8"))
    b = mismatches(p.read_text(encoding="utf-8"))
    print(f"{rel}: mismatched rows base={len(a)} after={len(b)}")
    if len(a) != len(b) or a != b:
        for n, w, k, s in b:
            print(f"   after  line {n}: header {w} cells, row {k}: {s!r}")
        for n, w, k, s in a:
            print(f"   base   line {n}: header {w} cells, row {k}: {s!r}")
