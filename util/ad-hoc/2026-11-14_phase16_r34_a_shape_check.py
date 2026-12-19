#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'shape_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed; renamed: out -> _out.
"""Lane 16P-R34A: shape checks of the files a pass touched, between two extracted trees.

usage: shape_check.py <old root> <new root> <width>=<path> [<width>=<path> ...]

For each file: (1) every Markdown table row's cell count against its table's header row (pipes inside code spans
and escaped pipes are not separators; fenced blocks are skipped); (2) every line the new version adds (by difflib
over whole lines) that is over 512 characters, or over the given width; (3) every added line, fences aside, with an
odd count of backticks. Prints counts and each offending line's number and length, and the first 100 characters.
"""
import difflib
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()



def cells(row: str) -> int:
    # count separators outside code spans, ignoring escaped pipes
    s = row.strip()
    _out = []
    i = 0
    in_code = False
    tick_run = 0
    n = 0
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s) and not in_code:
            i += 2
            continue
        if c == "`":
            j = i
            while j < len(s) and s[j] == "`":
                j += 1
            run = j - i
            if not in_code:
                in_code = True
                tick_run = run
            elif run == tick_run:
                in_code = False
            i = j
            continue
        if c == "|" and not in_code:
            n += 1
        i += 1
    # a row "| a | b |" has 3 separators and 2 cells
    lead = 1 if s.startswith("|") else 0
    trail = 1 if s.endswith("|") and not s.endswith("\\|") else 0
    return n + 1 - lead - trail


def fences(lines):
    """Yield (index, in_fence) for each line."""
    in_f = False
    marker = None
    for i, ln in enumerate(lines):
        m = re.match(r"^\s*(```+|~~~+)", ln)
        if m:
            if not in_f:
                in_f = True
                marker = m.group(1)[0]
                yield i, True
                continue
            if m.group(1)[0] == marker:
                in_f = False
                yield i, True
                continue
        yield i, in_f


def main() -> int:
    old_root, new_root = sys.argv[1], sys.argv[2]
    bad = 0
    for spec in sys.argv[3:]:
        width_s, path = spec.split("=", 1)
        width = int(width_s)
        old = _p16_read(f"{old_root}/{path}", encoding="utf-8").split("\n")
        new = _p16_read(f"{new_root}/{path}", encoding="utf-8").split("\n")
        infence = dict(fences(new))
        # tables
        rows = tables = wrong = 0
        i = 0
        while i < len(new):
            if not infence[i] and new[i].lstrip().startswith("|") and i + 1 < len(new) and re.match(r"^\s*\|?\s*:?-{1,}", new[i + 1].replace(" ", "")) and set(new[i + 1].strip()) <= set("|:- "):
                head = cells(new[i])
                tables += 1
                j = i
                while j < len(new) and new[j].lstrip().startswith("|") and not infence[j]:
                    rows += 1
                    if cells(new[j]) != head:
                        wrong += 1
                        print(f"  TABLE {path}:{j + 1}: {cells(new[j])} cells, header {head} (at :{i + 1})")
                    j += 1
                i = j
                continue
            i += 1
        # added lines
        sm = difflib.SequenceMatcher(a=old, b=new, autojunk=False)
        added = []
        for tag, _i1, _i2, j1, j2 in sm.get_opcodes():
            if tag in ("replace", "insert"):
                added.extend(range(j1, j2))
        over512 = [k for k in added if len(new[k]) > 512]
        overw = [k for k in added if len(new[k]) > width]
        odd = [k for k in added if not infence[k] and new[k].count("`") % 2]
        widest = max((len(new[k]) for k in added), default=0)
        print(f"{path}: {tables} tables, {rows} rows, {wrong} with a wrong cell count; {len(added)} added lines, widest {widest}; over 512: {len(over512)}; over {width}: {len(overw)}; odd backticks: {len(odd)}")
        for k in over512:
            print(f"  OVER512 :{k + 1} len {len(new[k])}: {new[k][:100]}")
        for k in overw[:40]:
            print(f"  OVER{width} :{k + 1} len {len(new[k])}: {new[k][:100]}")
        for k in odd[:40]:
            print(f"  ODD :{k + 1} ticks {new[k].count('`')}: {new[k][:100]}")
        bad += wrong + len(over512) + len(odd)
    return 0


if __name__ == "__main__":
    sys.exit(main())
