# Archived 2026-11-06: Phase 16 review, round 28, Lane 16P-R28A (replay and re-derivation of round 27's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o archived twice, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R28A: shape checks on round 27's added lines (git diff -U0 bec1f529 c5e1a1bb).

For every added line: over 512; over 118 in the ledger, h1025 or the archive record; over 140 in the parent; an odd
count of backticks in a Markdown line outside a fence (fence state tracked over the whole new file). Also counts every
table row's cells against its table's header in the given Markdown files (whole files, frozen copies).
Usage: python3 shape.py <diff file> <new-files dir map: name=path ...>
"""

import re
import sys
from pathlib import Path

WIDTH = {
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md": 118,
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md": 118,
    "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md": 118,
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md": 140,
}


def added(diff):
    out = {}
    cur = None
    newno = 0
    for line in Path(diff).read_text(encoding="utf-8").split("\n"):
        if line.startswith("+++ "):
            cur = line[6:] if line.startswith("+++ b/") else None
            continue
        if line.startswith("@@ "):
            m = re.match(r"@@ -\S+ \+(\d+)(?:,(\d+))? @@", line)
            newno = int(m.group(1))
            continue
        if cur and line.startswith("+") and not line.startswith("+++"):
            out.setdefault(cur, []).append((newno, line[1:]))
            newno += 1
    return out


def fences(lines):
    # True for each line inside a fenced block (the fence lines themselves count as inside)
    inside, flags = False, []
    for ln in lines:
        s = ln.lstrip()
        if s.startswith("```") or s.startswith("~~~"):
            flags.append(True)
            inside = not inside
            continue
        flags.append(inside)
    return flags


def cells(row):
    s = row.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    # split on | not escaped and not inside a code span
    out, cur, span, prev = [], "", False, ""
    for ch in s:
        if ch == "`":
            span = not span
        if ch == "|" and not span and prev != "\\":
            out.append(cur)
            cur = ""
        else:
            cur += ch
        prev = ch
    out.append(cur)
    return len(out)


def tables(path, lines, fl):
    bad = []
    i = 0
    while i < len(lines):
        ln = lines[i]
        if not fl[i] and ln.lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|?\s*:?-{3,}", lines[i + 1]):
            n = cells(ln)
            j = i + 1
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                if cells(lines[j]) != n:
                    bad.append((j + 1, cells(lines[j]), n))
                j += 1
            i = j
        else:
            i += 1
    return bad


def main():
    diff = sys.argv[1]
    maps = dict(a.split("=", 1) for a in sys.argv[2:])
    add = added(diff)
    for path, rows in sorted(add.items()):
        md = path.endswith(".md")
        newtext = Path(maps[path]).read_text(encoding="utf-8").split("\n") if path in maps else None
        fl = fences(newtext) if newtext else None
        over512 = [(n, len(t)) for n, t in rows if len(t) > 512]
        w = WIDTH.get(path)
        overw = [(n, len(t)) for n, t in rows if w and len(t) > w]
        odd = []
        if md and newtext:
            odd = [(n, t.count("`")) for n, t in rows if t.count("`") % 2 and not fl[n - 1]]
        msg = f"{path}: {len(rows)} added"
        if over512:
            msg += f"; over 512 {over512}"
        if overw:
            msg += f"; over {w} {overw[:20]}"
        if odd:
            msg += f"; odd backticks {odd}"
        print(msg)
    for path, p in sorted(maps.items()):
        lines = Path(p).read_text(encoding="utf-8").split("\n")
        if not path.endswith(".md"):
            continue
        bad = tables(path, lines, fences(lines))
        print(f"TABLES {path}: {len(bad)} mismatched rows {bad[:10]}")


if __name__ == "__main__":
    main()
