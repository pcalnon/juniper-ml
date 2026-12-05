#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkW/w_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Fork W of Lane 16P-R34A: list every line-number cite in the text round 33 added (36ef1019 -> 4963cb52).

For each file: the added lines (difflib over whole lines) are grouped into runs of consecutive lines, each run is
flattened (line breaks and indentation to one space), and every backticked cite `:N`, `:N-M`, `path:N` or
`path:N-M`, and every unbackticked "line N" / "lines N to M" / "lines N and M", is printed with the new file's line
it stands on and <ctx> characters of text before it and 50 after.

usage: w_cites.py <old root> <new root> <ctx> <path> [<path> ...]
"""
import difflib
import os
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


CITE = re.compile(r"`(?:[^`\s]*?):(\d+)(?:-(\d+))?`|\blines? (\d[\d,]*)(?: (?:to|and) (\d[\d,]*))?")


def main():
    old_root, new_root, ctx = sys.argv[1], sys.argv[2], int(sys.argv[3])
    for path in sys.argv[4:]:
        op = os.path.join(old_root, path)
        old = _p16_read(op, encoding="utf-8").split("\n") if os.path.exists(op) else []
        new = _p16_read(os.path.join(new_root, path), encoding="utf-8").split("\n")
        runs = []
        for tag, _i1, _i2, j1, j2 in difflib.SequenceMatcher(a=old, b=new, autojunk=False).get_opcodes():
            if tag in ("replace", "insert"):
                runs.append((j1, j2))
        n = 0
        print(f"== {os.path.basename(path)}")
        for j1, j2 in runs:
            starts, flat, pos = [], [], 0
            for k in range(j1, j2):
                body = new[k].strip()
                starts.append((pos, k + 1))
                flat.append(body)
                pos += len(body) + 1
            text = " ".join(flat)
            for m in CITE.finditer(text):
                line = 1
                for p, ln in starts:
                    if p > m.start():
                        break
                    line = ln
                n += 1
                print(f"  :{line} {m.group(0)} | …{text[max(0, m.start() - ctx):m.start()]}[{m.group(0)}]{text[m.end():m.end() + 50]}")
        print(f"  ({n} cites)")


if __name__ == "__main__":
    main()
