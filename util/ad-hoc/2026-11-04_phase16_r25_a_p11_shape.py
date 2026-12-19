#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 25, Lane 16P-R25A (replay and re-derivation of round 24's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p11_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R25A probe 11: shape checks on round 24's Markdown.

1. Tables: in each named file (at c356c26c, under <root>), every table row's cell count against its table's header
   row (cells split on '|' outside code spans and not escaped); reports each mismatch with whether round 24 added it.
2. Added lines (from a `git diff -U0` file): over 512; over 118 in the ledger, h1025 and the archive record; over 140 in
   the parent; odd backtick count outside fences (fence state tracked in the full file).
3. Added lines in wrapped paragraphs whose next line's first token would fit after them (a short line), with the
   paragraph's own wrap width taken as its widest line.
Usage: python3 p11_shape.py <root> <diff_U0.txt>"""
import re
import sys
from pathlib import Path

root, diffp = Path(sys.argv[1]), Path(sys.argv[2])
LIMIT = {
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md": 118,
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md": 118,
    "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md": 118,
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md": 140,
}


def cells(row):
    out, cur, span, esc = [], "", False, False
    for ch in row:
        if esc:
            cur += ch
            esc = False
            continue
        if ch == "\\":
            esc = True
            cur += ch
            continue
        if ch == "`":
            span = not span
        if ch == "|" and not span:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    s = row.strip()
    n = len(out)
    if s.startswith("|"):
        n -= 1
    if s.endswith("|") and len(s) > 1:
        n -= 1
    return n


# added lines per file
added = {}
cur = None
for line in diffp.read_text(encoding="utf-8").split("\n"):
    if line.startswith("+++ b/"):
        cur = line[6:]
        added[cur] = set()
    elif line.startswith("@@") and cur:
        m = re.match(r"@@ -\S+ \+(\d+)(?:,(\d+))? @@", line)
        start, cnt = int(m.group(1)), int(m.group(2) or "1")
        added[cur].update(range(start, start + cnt))

for path, nums in added.items():
    lines = (root / path).read_text(encoding="utf-8").split("\n")
    # fences
    fence = [False] * (len(lines) + 1)
    inside = False
    for i, ln in enumerate(lines, 1):
        if re.match(r"^\s*(```|~~~)", ln):
            fence[i] = True
            inside = not inside
            continue
        fence[i] = inside
    # tables
    mism = []
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith("|") and not fence[i + 1]:
            j = i
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                j += 1
            head = cells(lines[i])
            for k in range(i, j):
                n = cells(lines[k])
                if n != head:
                    mism.append((k + 1, n, head, (k + 1) in nums))
            i = j
        else:
            i += 1
    print(f"== {path}: {len(nums)} added lines; table rows not matching their header: {len(mism)}")
    for k, n, h, a in mism:
        print(f"   table :{k} cells {n} header {h} added-by-r24 {a}")
    lim = LIMIT.get(path)
    for k in sorted(nums):
        if k > len(lines):
            continue
        ln = lines[k - 1]
        flags = []
        if len(ln) > 512:
            flags.append(f">512 ({len(ln)})")
        if lim and len(ln) > lim and not fence[k]:
            flags.append(f">{lim} ({len(ln)})")
        if not fence[k] and ln.count("`") % 2 and not re.match(r"^\s*(```|~~~)", ln):
            flags.append(f"odd backticks ({ln.count('`')})")
        if flags:
            print(f"   added :{k} {', '.join(flags)}: {ln[:90]!r}")
    # short lines among added lines, within a paragraph (next line same indent, non-empty, not an opener)
    for k in sorted(nums):
        if k >= len(lines) or fence[k]:
            continue
        ln, nx = lines[k - 1], lines[k]
        if not ln.strip() or not nx.strip():
            continue
        ind_ln = len(ln) - len(ln.lstrip(" "))
        ind_nx = len(nx) - len(nx.lstrip(" "))
        body = nx.lstrip(" ")
        if re.match(r"([-*+] |#{1,6} |\d+[.)] |\||```|~~~)", body):
            continue
        if ln.lstrip(" ").startswith("> ") != nx.lstrip(" ").startswith("> "):
            continue
        cont_ind = ind_nx
        m = re.match(r"^( *)([-*+] |\d+[.)] )", ln)
        if m:
            cont_ind = len(m.group(0))
        if ind_nx != cont_ind and ind_nx != ind_ln:
            continue
        # paragraph width: widest line among neighbours +-8
        lo, hi = max(0, k - 9), min(len(lines), k + 8)
        width = max(len(x) for x in lines[lo:hi] if not x.lstrip().startswith("|"))
        if lim:
            width = min(width, lim)
        tok = body[2:] if body.startswith("> ") else body
        t0 = re.split(r" (?=(?:[^`]*`[^`]*`)*[^`]*$)", tok, maxsplit=1)[0]
        if len(ln) + 1 + len(t0) <= width:
            print(f"   short :{k} ({len(ln)}) next token {t0[:40]!r} ({len(t0)}) fits within {width}")
