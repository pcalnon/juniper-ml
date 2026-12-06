#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3A (replay and re-derivation of round 2's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'cq/invert_fix.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Rebuild a fixed probe's text before the CodeQL fixes from the freeze alone, by inverting the fixer's rules.

  - drop the fixer's header line;
  - drop the helper block ('', '', the helper comment, each helper's lines and a blank);
  - json.loads(_p16_read(A)) -> json.load(open(A)); _p16_read(A) -> open(A).read(); _p16_lines(A) -> open(A);
    _p16_write(B, A) -> open(A).write(B);
  - each "renamed: n -> _n": the first '_n' in an assignment target goes back to 'n';
  - each "dropped import(s): m": 'import m' re-inserted in alphabetical order among the top-level plain imports
    (a convention, not a record: the header names the module, not its line).

Usage: invert_fix.py <fixed.py> <out.py>      (prints what it inverted)
"""
import re
import sys
from pathlib import Path

HDR = re.compile(r"^# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes\.py: (\d+) open\(\) closed(?:; dropped import\(s\): ([^;]+?))?(?:; renamed: (.+?))?\.$")
HELPER_COMMENT = "# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block."
HELPER_LEN = {"_p16_read": 3, "_p16_lines": 3, "_p16_write": 3}


def close_paren(s, i):
    depth, q, j = 0, None, i
    while j < len(s):
        c = s[j]
        if q:
            if c == "\\":
                j += 2
                continue
            if c == q:
                q = None
        elif c in "\"'":
            q = c
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return j
        j += 1
    raise ValueError("unbalanced")


def top_comma(s):
    depth, q, j = 0, None, 0
    while j < len(s):
        c = s[j]
        if q:
            if c == "\\":
                j += 2
                continue
            if c == q:
                q = None
        elif c in "\"'":
            q = c
        elif c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == "," and depth == 0:
            return j
        j += 1
    raise ValueError("no top-level comma")


def invert_line(line):
    n = 0
    while True:
        m = re.search(r"json\.loads\(_p16_read\(", line)
        if m:
            lp = m.end() - 1
            rp = close_paren(line, lp)
            args = line[lp + 1:rp]
            assert line[rp + 1] == ")", line
            line = line[:m.start()] + f"json.load(open({args}))" + line[rp + 2:]
            n += 1
            continue
        m = re.search(r"(?<![\w.])_p16_read\(", line)
        if m:
            lp = m.end() - 1
            rp = close_paren(line, lp)
            line = line[:m.start()] + f"open({line[lp + 1:rp]}).read()" + line[rp + 1:]
            n += 1
            continue
        m = re.search(r"(?<![\w.])_p16_lines\(", line)
        if m:
            lp = m.end() - 1
            rp = close_paren(line, lp)
            line = line[:m.start()] + f"open({line[lp + 1:rp]})" + line[rp + 1:]
            n += 1
            continue
        m = re.search(r"(?<![\w.])_p16_write\(", line)
        if m:
            lp = m.end() - 1
            rp = close_paren(line, lp)
            inner = line[lp + 1:rp]
            k = top_comma(inner)
            data, args = inner[:k], inner[k + 1:].lstrip()
            line = line[:m.start()] + f"open({args}).write({data})" + line[rp + 1:]
            n += 1
            continue
        return line, n


def invert(text):
    lines = text.split("\n")
    notes = []
    hdr = [i for i, ln in enumerate(lines[:10]) if HDR.match(ln)]
    assert len(hdr) == 1, "no fixer header line"
    m = HDR.match(lines[hdr[0]])
    n_open = int(m.group(1))
    dropped = [x.strip() for x in m.group(2).split(",")] if m.group(2) else []
    renamed = [x.strip().split(" -> ")[0] for x in m.group(3).split(",")] if m.group(3) else []
    del lines[hdr[0]]
    if HELPER_COMMENT in lines:
        c = lines.index(HELPER_COMMENT)
        assert lines[c - 1] == "" and lines[c - 2] == ""
        j = c + 1
        while j < len(lines) and lines[j].startswith("def _p16_"):
            name = lines[j][4:lines[j].index("(")]
            j += HELPER_LEN[name]
            assert lines[j] == "", (name, lines[j])
            j += 1
        del lines[c - 2:j]
        notes.append(f"helper block removed ({j - c + 2} lines)")
    opened = 0
    # Only real call sites: a probe can hold the helpers' names in its own strings (pair_unfix, cq_inventory).
    import io
    import tokenize
    code_rows = set()
    if n_open:
        for tok in tokenize.generate_tokens(io.StringIO("\n".join(lines)).readline):
            if tok.type == tokenize.NAME and tok.string in ("_p16_read", "_p16_lines", "_p16_write"):
                code_rows.add(tok.start[0] - 1)
    for i, ln in enumerate(lines):
        if i not in code_rows:
            continue
        new, k = invert_line(ln)
        if k:
            lines[i] = new
            opened += k
    assert opened == n_open, (opened, n_open)
    for name in renamed:
        for i, ln in enumerate(lines):
            target, eq, rest = ln.partition("=")
            if eq and not rest.startswith("=") and re.search(rf"\b_{name}\b", target):
                lines[i] = re.sub(rf"\b_{name}\b", name, target, count=1) + eq + rest
                notes.append(f"renamed back: _{name} -> {name} (line {i + 1})")
                break
        else:
            raise ValueError(f"binding of _{name} not found")
    for mod in dropped:
        plain = [i for i, ln in enumerate(lines) if re.match(r"^import \S", ln)]
        frm = [i for i, ln in enumerate(lines) if re.match(r"^from \S+ import ", ln)]
        pos = None
        for i in plain:
            first = lines[i][len("import "):].split(",")[0].split(" as ")[0].strip()
            if first > mod:
                pos = i
                break
        if pos is None:
            pos = (plain[-1] + 1) if plain else (frm[0] if frm else None)
        assert pos is not None, "no import block"
        lines.insert(pos, f"import {mod}")
        notes.append(f"import {mod} re-inserted at line {pos + 1} (alphabetical guess)")
    notes.append(f"{opened} open() forms inverted")
    return "\n".join(lines), notes


if __name__ == "__main__":
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    text, notes = invert(src.read_text(encoding="utf-8"))
    out.write_text(text, encoding="utf-8")
    print(src.name, "|", "; ".join(notes))
