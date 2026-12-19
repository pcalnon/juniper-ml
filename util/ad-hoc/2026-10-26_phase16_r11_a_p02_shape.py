#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 11, Lane 16P-R11A (replay and re-derivation of round 10's pass, records, probes and docstring change) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p02_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R11A probe 02: table shape in the pass's 7 files and the round-10 handoff, and the pass's long lines.

Reads ``want/`` (``6a098df8``'s copies) and ``pass_files_diff.txt`` (``git diff 0f552d03 6a098df8`` over the 7 files).
For every markdown table (a run of lines starting with ``|``), each row's cell count is compared with its header's,
by GFM's rule (split on every ``|`` not escaped by a backslash, code spans included) and, as a control, with pipes
inside backtick spans ignored. Then every ``+`` line of the diff longer than 512 characters is listed.
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WANT = HERE / "want"


def cells_gfm(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return len(re.split(r"(?<!\\)\|", s))


def cells_codeaware(line):
    s = line.strip()
    out, buf, in_code, i = [], "", False, 0
    while i < len(s):
        c = s[i]
        if c == "`":
            in_code = not in_code
            buf += c
        elif c == "\\" and i + 1 < len(s) and s[i + 1] == "|":
            buf += "\\|"
            i += 1
        elif c == "|" and not in_code:
            out.append(buf)
            buf = ""
        else:
            buf += c
        i += 1
    out.append(buf)
    if out and out[0].strip() == "":
        out = out[1:]
    if out and out[-1].strip() == "":
        out = out[:-1]
    return len(out)


def tables(lines):
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith("|"):
            j = i
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                j += 1
            yield i, lines[i:j]
            i = j
        else:
            i += 1


def main():
    files = sorted(p for p in WANT.rglob("*.md"))
    total_tables = total_rows = 0
    bad = []
    for f in files:
        lines = f.read_text(encoding="utf-8").split("\n")
        nt = nr = 0
        for start, rows in tables(lines):
            nt += 1
            hdr = cells_gfm(rows[0])
            hdr_c = cells_codeaware(rows[0])
            for k, r in enumerate(rows):
                nr += 1
                g = cells_gfm(r)
                c = cells_codeaware(r)
                if g != hdr or c != hdr_c:
                    bad.append((f.relative_to(WANT), start + k + 1, hdr, g, hdr_c, c, r[:140]))
        total_tables += nt
        total_rows += nr
        print(f"{str(f.relative_to(WANT))[:90]:90s} tables={nt:3d} rows={nr:4d}")
    print(f"TOTAL tables={total_tables} rows={total_rows} mismatched={len(bad)}")
    for b in bad:
        print("  MISMATCH", b)

    # Long added lines.
    diff = (HERE / "pass_files_diff.txt").read_text(encoding="utf-8").split("\n")
    cur = None
    long_added = []
    n_added = 0
    for ln in diff:
        if ln.startswith("+++ b/"):
            cur = ln[6:]
            continue
        if ln.startswith("+") and not ln.startswith("+++"):
            n_added += 1
            body = ln[1:]
            if len(body) > 512:
                long_added.append((cur, len(body), body[:120]))
    print(f"added lines={n_added}; over 512 chars={len(long_added)}")
    for x in long_added:
        print("  LONG", x)
    # Longest added lines, for the record.
    lens = []
    cur = None
    for ln in diff:
        if ln.startswith("+++ b/"):
            cur = ln[6:]
            continue
        if ln.startswith("+") and not ln.startswith("+++"):
            lens.append((len(ln) - 1, Path(cur).name[:50]))
    lens.sort(reverse=True)
    print("five longest added:", lens[:5])
    return 0


if __name__ == "__main__":
    sys.exit(main())
