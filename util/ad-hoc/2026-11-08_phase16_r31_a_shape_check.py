#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'shape_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Shape checks on round 30's freeze (36f40700), from a ``git diff -U0 63129d40 36f40700`` file and the frozen copies
of the markdown files under frozen/:

1. tables: for every markdown table in the 7 pass files and the two new handoffs (and the four new reports/ files),
   each row's cell count against its header's (cells split on unescaped ``|``; a row's leading and trailing pipe
   dropped);
2. the added lines (``+`` lines of the diff, with their new line numbers): over 512 characters in any file; over 118
   in the ledger, h1025 or the archive record; and, in a markdown file outside a fence, an odd count of backticks;
3. short lines among the added markdown lines: the next line continues the paragraph (same indent, not opening a
   block) and its first token (a code span whole with what touches it) would fit within 118 (117 for ``> ``).

Usage: shape_check.py DIFF_FILE FROZEN_ROOT
"""
import re
import sys
from pathlib import Path

D = "prompts/thread-handoff_automated-prompts/"
LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
H1025 = D + "HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md"
ARCH = "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md"
TABLE_FILES = [
    LEDGER, H1025,
    "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md", ARCH,
    D + "HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",
    D + "HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md",
    D + "HANDOFF_2026-11-06_canopy-phase16-round29-reports-in-pass-next.md",
    D + "HANDOFF_2026-11-07_canopy-phase16-round29-frozen-round30-next.md",
    D + "HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md",
    "reports/e2e-canopy-2026-09-02/consensus/2026-11-07_validator_reports_phase16_port_round30.md",
    "reports/e2e-canopy-2026-09-02/drafts/lane16PR30_common_brief.md",
    "reports/e2e-canopy-2026-09-02/drafts/lane16PR30A_phase16_port_brief.md",
    "reports/e2e-canopy-2026-09-02/drafts/lane16PR30B_phase16_port_brief.md",
]
OPENER = re.compile(r"^(?:[-*+] |\d+[.)] |#{1,6}( |$)|\||>|```|~~~|<!--|<[A-Za-z/])")
ITEM = re.compile(r"^(\s*)(?:[-*+] |\d+[.)] )")


def cells(row):
    s = row.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return len(re.split(r"(?<!\\)\|", s))


def tables(path, root):
    lines = (root / path).read_text(encoding="utf-8").split("\n")
    bad, n_tables, n_rows = [], 0, 0
    k, fence = 0, False
    while k < len(lines):
        ln = lines[k]
        if ln.lstrip().startswith("```"):
            fence = not fence
        if not fence and ln.lstrip().startswith("|") and k + 1 < len(lines) and re.match(r"^\s*\|?\s*:?-{3,}", lines[k + 1]):
            n_tables += 1
            head = cells(ln)
            j = k + 1
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                n_rows += 1
                c = cells(lines[j])
                if c != head and j != k + 1 or (j == k + 1 and c != head):
                    bad.append((j + 1, c, head))
                j += 1
            k = j
            continue
        k += 1
    return n_tables, n_rows, bad


def added(diff_text):
    out = {}
    path = None
    newno = None
    for ln in diff_text.split("\n"):
        if ln.startswith("+++ "):
            path = ln[6:] if ln.startswith("+++ b/") else None
            continue
        if ln.startswith("@@ "):
            m = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", ln)
            newno = int(m.group(1))
            continue
        if path is None or newno is None:
            continue
        if ln.startswith("+") and not ln.startswith("+++"):
            out.setdefault(path, []).append((newno, ln[1:]))
            newno += 1
        elif ln.startswith("-") and not ln.startswith("---"):
            pass
    return out


def fence_map(lines):
    inside, fence = set(), False
    for k, ln in enumerate(lines, 1):
        if ln.lstrip().startswith("```") or ln.lstrip().startswith("~~~"):
            fence = not fence
            inside.add(k)
            continue
        if fence:
            inside.add(k)
    return inside


def first_token(body):
    """The builder's span-safe first token: a space inside a code span does not end it."""
    rest = body.lstrip(" ")
    cur, in_span = "", False
    for ch in rest:
        if ch == "`":
            in_span = not in_span
        if ch == " " and not in_span:
            break
        cur += ch
    return cur


def main():
    diff_text = Path(sys.argv[1]).read_text(encoding="utf-8")
    root = Path(sys.argv[2])
    print("== 1. tables")
    for p in TABLE_FILES:
        n_t, n_r, bad = tables(p, root)
        print(f"{p}: {n_t} tables, {n_r} rows, {len(bad)} mismatched")
        for row, c, h in bad:
            print(f"   row {row}: {c} cells, header {h}")
    adds = added(diff_text)
    print("== 2. added lines: widths and backticks")
    total = sum(len(v) for v in adds.values())
    print(f"{total} added lines in {len(adds)} files")
    for p, lst in sorted(adds.items()):
        md = p.endswith(".md")
        fences = set()
        if md and (root / p).exists():
            fences = fence_map((root / p).read_text(encoding="utf-8").split("\n"))
        for n, t in lst:
            if len(t) > 512:
                print(f"  OVER512 {p}:{n} {len(t)}")
            if p in (LEDGER, H1025, ARCH) and len(t) > 118:
                print(f"  OVER118 {p}:{n} {len(t)}")
            if md and n not in fences and t.count("`") % 2:
                print(f"  ODD {p}:{n}: {t[:100]!r}")
    print("== 3. short added markdown lines (next line continues and its first token fits)")
    for p, lst in sorted(adds.items()):
        if not p.endswith(".md") or not (root / p).exists():
            continue
        lines = (root / p).read_text(encoding="utf-8").split("\n")
        fences = fence_map(lines)
        for n, t in lst:
            if n in fences or not t.strip() or n >= len(lines):
                continue
            nxt = lines[n]
            if not nxt.strip() or (n + 1) in fences:
                continue
            quoted = t.startswith(">")
            if nxt.startswith(">") != quoted:
                continue
            body = t[2:] if t.startswith("> ") else t
            nbody = nxt[2:] if nxt.startswith("> ") else nxt
            item = ITEM.match(body)
            cont = len(item.group(0)) if item else len(body) - len(body.lstrip(" "))
            nind = len(nbody) - len(nbody.lstrip(" "))
            if OPENER.match(nbody.lstrip(" ")) or nind != cont or re.match(r"^\*\*[^*]+\*\*:", nbody.lstrip(" ")):
                continue
            width = 117 if quoted else 118
            tok = first_token(nbody)
            if len(t) + 1 + len(tok) <= width:
                print(f"  SHORT {p}:{n} ({len(t)}) could take {tok[:40]!r}")


if __name__ == "__main__":
    main()
