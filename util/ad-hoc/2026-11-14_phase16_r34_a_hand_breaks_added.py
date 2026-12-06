#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'hand_breaks_added.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Lane 16P-R34A: the hand-break rule of util/ad-hoc/2026-11-07_phase16_r30_a_hand_breaks.py, restricted to the
lines a pass added (a break counts when the short line or the line after it is an added line).

usage: hand_breaks_added.py <old root> <new root> <width>=<path> [...]
Prints each break's line number in the new file, the line's length, the next token's length, and both lines' heads.
"""
import difflib
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


OPEN = re.compile(r"^\s*([-*+] |\d+[.)] |#{1,6}( |$)|\||```|~~~|>|<[a-zA-Z/!])")


def main():
    old_root, new_root = sys.argv[1], sys.argv[2]
    for spec in sys.argv[3:]:
        w, path = spec.split("=", 1)
        width = int(w)
        old = _p16_read(f"{old_root}/{path}", encoding="utf-8").split("\n")
        lines = _p16_read(f"{new_root}/{path}", encoding="utf-8").split("\n")
        sm = difflib.SequenceMatcher(a=old, b=lines, autojunk=False)
        added = set()
        for tag, _i1, _i2, j1, j2 in sm.get_opcodes():
            if tag in ("replace", "insert"):
                added.update(range(j1, j2))
        fence = False
        breaks = []
        for i, ln in enumerate(lines):
            s = ln.strip()
            if s.startswith(("```", "~~~")):
                fence = not fence
                continue
            if fence:
                continue
            if not s or s.startswith("|") or re.match(r"^#{1,6}( |$)", s):
                continue
            if i + 1 >= len(lines):
                continue
            nxt = lines[i + 1]
            if not nxt.strip() or OPEN.match(nxt):
                continue
            body = nxt.lstrip()
            m = re.match(r"^[^\s`]*`[^`]*`\S*", body)
            tok = m.group(0) if m else body.split()[0]
            if len(ln) + 1 + len(tok) <= width and (i in added or (i + 1) in added):
                breaks.append((i + 1, len(ln), len(tok), i in added, (i + 1) in added))
        print(f"{path}: {len(added)} added lines; hand breaks at {width} touching an added line: {len(breaks)}")
        for b, ll, tl, a0, a1 in breaks:
            print(f"  :{b} len {ll} + 1 + next token {tl} <= {width}  (line added {a0}, next added {a1})")
            print(f"     | {lines[b - 1][:90]}")
            print(f"     | {lines[b][:90]}")


if __name__ == "__main__":
    main()
