#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkW/w_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Fork W of Lane 16P-R34A: shape of what round 33 added (36ef1019 -> 4963cb52) in the pass's ten files and r33rp.

For each file given as <width>=<path> (a file absent from the old root is all new):
- every Markdown table row's cell count against its table's header (pipes in code spans and escaped pipes are not
  separators; fenced blocks skipped);
- the lines the new version adds (difflib over whole lines): how many, the widest, those over 512, those over the
  width, and those, fences aside, with an odd count of backticks;
- hand breaks touching an added line: a line followed by a line of the same paragraph whose first token (a code span
  with what touches it being one token) would fit on it within the width. Unlike the archived hand_breaks probe, a
  block-quote line ("> ") is followed into the next "> " line (the banners are quotes), at the same width.
usage: w_shape.py <old root> <new root> <width>=<path> [...]
"""
import difflib
import os
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


OPEN = re.compile(r"^\s*([-*+] |\d+[.)] |#{1,6}( |$)|\||```|~~~|>|<[a-zA-Z/!])")
QOPEN = re.compile(r"^([-*+] |\d+[.)] |#{1,6}( |$)|\||```|~~~|>|<[a-zA-Z/!])")


def cells(row):
    s = row.strip()
    i, in_code, tick_run, n = 0, False, 0, 0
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
                in_code, tick_run = True, run
            elif run == tick_run:
                in_code = False
            i = j
            continue
        if c == "|" and not in_code:
            n += 1
        i += 1
    lead = 1 if s.startswith("|") else 0
    trail = 1 if s.endswith("|") and not s.endswith("\\|") else 0
    return n + 1 - lead - trail


def fence_map(lines):
    out, in_f, marker = {}, False, None
    for i, ln in enumerate(lines):
        m = re.match(r"^\s*(```+|~~~+)", ln)
        if m and not in_f:
            in_f, marker = True, m.group(1)[0]
            out[i] = True
            continue
        if m and in_f and m.group(1)[0] == marker:
            in_f = False
            out[i] = True
            continue
        out[i] = in_f
    return out


def first_token(body):
    m = re.match(r"^[^\s`]*`[^`]*`\S*", body)
    return m.group(0) if m else body.split()[0]


def main():
    old_root, new_root = sys.argv[1], sys.argv[2]
    for spec in sys.argv[3:]:
        w, path = spec.split("=", 1)
        width = int(w)
        op = os.path.join(old_root, path)
        old = _p16_read(op, encoding="utf-8").split("\n") if os.path.exists(op) else []
        new = _p16_read(os.path.join(new_root, path), encoding="utf-8").split("\n")
        inf = fence_map(new)
        tables = rows = wrong = 0
        i = 0
        while i < len(new):
            if not inf[i] and new[i].lstrip().startswith("|") and i + 1 < len(new) and set(new[i + 1].strip()) <= set("|:- ") and "-" in new[i + 1]:
                head = cells(new[i])
                tables += 1
                j = i
                while j < len(new) and new[j].lstrip().startswith("|") and not inf[j]:
                    rows += 1
                    if cells(new[j]) != head:
                        wrong += 1
                        print(f"  TABLE {path}:{j + 1}: {cells(new[j])} cells, header {head} (at :{i + 1})")
                    j += 1
                i = j
                continue
            i += 1
        added = set()
        for tag, _i1, _i2, j1, j2 in difflib.SequenceMatcher(a=old, b=new, autojunk=False).get_opcodes():
            if tag in ("replace", "insert"):
                added.update(range(j1, j2))
        over512 = sorted(k for k in added if len(new[k]) > 512)
        overw = sorted(k for k in added if len(new[k]) > width)
        odd = sorted(k for k in added if not inf[k] and new[k].count("`") % 2)
        breaks = []
        for k, ln in enumerate(new[:-1]):
            if inf[k] or not ln.strip():
                continue
            nxt = new[k + 1]
            if not nxt.strip() or inf[k + 1]:
                continue
            if not (k in added or (k + 1) in added):
                continue
            if ln.startswith("> ") and nxt.startswith("> "):
                body = nxt[2:].lstrip()
                if not body or QOPEN.match(body):
                    continue
                if ln[2:].lstrip().startswith(("|", "#")):
                    continue
            else:
                s = ln.strip()
                if s.startswith("|") or re.match(r"^#{1,6}( |$)", s) or OPEN.match(nxt):
                    continue
                body = nxt.lstrip()
            tok = first_token(body)
            if len(ln) + 1 + len(tok) <= width:
                breaks.append((k + 1, len(ln), len(tok)))
        name = os.path.basename(path)
        print(f"{name}: {len(new) - 1} lines; {tables} tables, {rows} rows, {wrong} wrong; added {len(added)}, widest {max((len(new[k]) for k in added), default=0)}; over 512: {[(k + 1, len(new[k])) for k in over512]}; over {width}: {len(overw)}; odd backticks: {[k + 1 for k in odd]}; hand breaks at {width}: {len(breaks)}")
        for k in overw[:60]:
            print(f"   OVER{width} :{k + 1} ({len(new[k])}) {new[k][:110]}")
        for b, ll, tl in breaks[:80]:
            print(f"   BREAK :{b} ({ll}) + 1 + {tl} | {new[b - 1][:70]!r} // {new[b][:60]!r}")


if __name__ == "__main__":
    main()
