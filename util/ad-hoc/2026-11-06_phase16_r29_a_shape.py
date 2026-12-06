#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: out -> _out.
"""Shape checks on round 28's Markdown files (the 9 the pass changes, the new handoff, the report archive and the three
briefs), and widths on every file round 28 added to or changed (including .py):

- every table row's cell count against its header (GFM: split on unescaped pipes, code spans included; and a naive
  count that ignores pipes inside code spans, for comparison);
- added lines over 512 anywhere, over 118 in the ledger, h1025 and the archive record, over 140 in the parent;
- added Markdown lines, fences aside, with an odd count of backticks;
- added lines that end short of their paragraph's wrap although the next line's first token would fit (width 118, 135
  for the parent), with the line numbers in 2c433c1b's files.

    python3 shape.py <old tree> <new tree> <list of new-tree paths, one per line>
"""
import difflib
import re
import sys
from pathlib import Path

old_root, new_root, listing = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
paths = [p for p in listing.read_text(encoding="utf-8").split("\n") if p]
W118 = ("notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
        "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
        "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md")
PARENT = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md"
OPEN = re.compile(r"^\s*([-*+] |\d+[.)] |#{1,6}( |$)|\||>|```|~~~)")


def cells_gfm(row):
    s = row.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return len(re.split(r"(?<!\\)\|", s))


def cells_naive(row):
    s = re.sub(r"`[^`]*`", "X", row.strip())
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return len(re.split(r"(?<!\\)\|", s))


def tok0(s):
    _out, cur, span = [], "", False
    for ch in s.strip():
        if ch == "`":
            span = not span
        if ch == " " and not span:
            return cur
        cur += ch
    return cur


for rel in paths:
    new = (new_root / rel).read_text(encoding="utf-8").split("\n")
    op = old_root / rel
    old = op.read_text(encoding="utf-8").split("\n") if op.exists() else []
    added = set()
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        if tag in ("insert", "replace"):
            added.update(range(j1, j2))
    is_md = rel.endswith(".md")
    report = []
    # widths
    for j in sorted(added):
        ln = new[j]
        if len(ln) > 512:
            report.append(f"OVER512 :{j + 1} ({len(ln)})")
        elif rel in W118 and len(ln) > 118:
            report.append(f"OVER118 :{j + 1} ({len(ln)})")
        elif rel == PARENT and len(ln) > 140:
            report.append(f"OVER140 :{j + 1} ({len(ln)})")
    if is_md:
        fence = False
        for j, ln in enumerate(new):
            if ln.lstrip().startswith(("```", "~~~")):
                fence = not fence
                continue
            if j in added and not fence and ln.count("`") % 2:
                report.append(f"ODD-BACKTICKS :{j + 1}")
        # tables
        j = 0
        while j < len(new) - 1:
            if new[j].lstrip().startswith("|") and re.match(r"^\s*\|?\s*:?-{2,}", new[j + 1]):
                hdr_g, hdr_n = cells_gfm(new[j]), cells_naive(new[j])
                k = j + 2
                while k < len(new) and new[k].lstrip().startswith("|"):
                    g, n = cells_gfm(new[k]), cells_naive(new[k])
                    if g != hdr_g or n != hdr_n:
                        report.append(f"TABLE :{k + 1} cells gfm {g}/{hdr_g} naive {n}/{hdr_n}{' (added)' if k in added else ''}")
                    k += 1
                j = k
            else:
                j += 1
        # short lines inside a paragraph
        width = 135 if rel == PARENT else 118
        fence = False
        for j in sorted(added):
            ln = new[j]
            if not ln.strip() or j + 1 >= len(new):
                continue
            nxt = new[j + 1]
            if not nxt.strip() or OPEN.match(nxt):
                continue
            ind_n = len(nxt) - len(nxt.lstrip(" "))
            ind_l = len(ln) - len(ln.lstrip(" "))
            q = ln.startswith(">") and nxt.startswith(">")
            if q:
                body = nxt[1:].lstrip()
                w = 117
            else:
                body = nxt.strip()
                w = width
                if ind_n < ind_l and not OPEN.match(ln):
                    continue
            t = tok0(body)
            if t and len(ln) + 1 + len(t) <= w and len(ln) < 0.8 * w:
                report.append(f"SHORT :{j + 1} ({len(ln)}) could take {t[:40]!r}")
    n_tables = sum(1 for k in range(len(new) - 1) if new[k].lstrip().startswith("|") and re.match(r"^\s*\|?\s*:?-{2,}", new[k + 1]))
    print(f"== {rel}: {len(added)} added lines; {n_tables} tables")
    for r in report:
        print("   " + r)
