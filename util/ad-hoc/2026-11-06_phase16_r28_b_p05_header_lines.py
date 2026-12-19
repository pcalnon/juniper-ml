#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 28, Lane 16P-R28B (adversarial on round 27's changes: O13 and C6 with the owner's answer of 2026-11-06, round 26's record as corrected, item 29's .sha time, the G5 account at 97, the banners, the records, the pre-freeze HEAD move and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p05_header_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R28B probe p05: header-line widths of archived files, and a line-by-line comparison of two sets.

For each .py file in DIR_A, print the widths of its first three lines; then, for each file of the same name in
DIR_B (matched on the part after the date prefix), report which lines differ. Prints only widths, counts and
line numbers, never file contents.

Usage: python3 -I p05_header_lines.py <dir_a> [<dir_b>]
"""
import sys
from pathlib import Path


def tail(name):
    # strip a leading YYYY-MM-DD_ date so differently dated copies match
    return name[11:] if len(name) > 11 and name[4] == "-" and name[10] == "_" else name


def main():
    a = Path(sys.argv[1])
    files = sorted(p for p in a.iterdir() if p.suffix in (".py", ".bash"))
    w1, w2, w3 = [], [], []
    for p in files:
        lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
        w1.append(len(lines[0]) if lines else 0)
        w2.append(len(lines[1]) if len(lines) > 1 else 0)
        w3.append(len(lines[2]) if len(lines) > 2 else 0)
    print(f"{a}: {len(files)} files; line1 widths {sorted(set(w1))}; line2 {min(w2)}..{max(w2)} {sorted(set(w2))}; line3 {sorted(set(w3))}")
    if len(sys.argv) > 2:
        b = Path(sys.argv[2])
        bmap = {tail(p.name): p for p in b.iterdir() if p.suffix in (".py", ".bash")}
        summary = {}
        for p in files:
            q = bmap.get(tail(p.name))
            if q is None:
                summary.setdefault("missing in B", []).append(p.name)
                continue
            la = p.read_text(encoding="utf-8", errors="replace").splitlines()
            lb = q.read_text(encoding="utf-8", errors="replace").splitlines()
            diff = [i + 1 for i in range(max(len(la), len(lb))) if (la[i] if i < len(la) else None) != (lb[i] if i < len(lb) else None)]
            summary.setdefault(tuple(diff[:6]), []).append(p.name)
        for k, v in summary.items():
            print(f"  lines differing {k}: {len(v)} files")


if __name__ == "__main__":
    main()
