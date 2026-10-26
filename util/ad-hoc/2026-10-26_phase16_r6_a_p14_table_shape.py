#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 6, Lane 16P-R6A (replay and re-derivation of round 5's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p14_table_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R6A probe 14: GFM table shape and added-line length for the files a pass touched.

Usage: p14_table_shape.py <diff -U0 file> <root> <path> [<path> ...]
For each path under <root>: every table (header row, delimiter row, then rows starting with '|', outside code
fences); each row's cell count (split on '|' not escaped by a backslash, outer pipes stripped) against its header's.
Lines the diff adds (new-side line numbers from its @@ headers) are flagged. Then every added line over 512 chars.
"""
import re
import sys
from pathlib import Path

DELIM = re.compile(r"^\|?\s*:?-{1,}:?\s*(\|\s*:?-{1,}:?\s*)*\|?\s*$")
HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")


def cells(row: str) -> int:
    s = row.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return len(re.split(r"(?<!\\)\|", s))


def added_lines(diff_path: Path) -> dict:
    out, cur, nline = {}, None, None
    for ln in diff_path.read_text(encoding="utf-8").splitlines():
        if ln.startswith("+++ "):
            cur = ln[6:] if ln.startswith("+++ b/") else ln[4:]
            out.setdefault(cur, {})
            continue
        m = HUNK.match(ln)
        if m:
            nline = int(m.group(1))
            continue
        if cur is None or nline is None:
            continue
        if ln.startswith("+"):
            out[cur][nline] = ln[1:]
            nline += 1
        elif ln.startswith("-") or ln.startswith("\\"):
            continue
        else:
            nline += 1
    return out


def main() -> int:
    diff_path, root = Path(sys.argv[1]), Path(sys.argv[2])
    adds = added_lines(diff_path)
    for rel in sys.argv[3:]:
        lines = (root / rel).read_text(encoding="utf-8").splitlines()
        added = adds.get(rel, {})
        in_fence = False
        tables = rows = 0
        mism = []
        i = 0
        while i < len(lines):
            ln = lines[i]
            if ln.lstrip().startswith("```"):
                in_fence = not in_fence
                i += 1
                continue
            if not in_fence and ln.lstrip().startswith("|") and i + 1 < len(lines) and DELIM.match(lines[i + 1].strip()):
                tables += 1
                want = cells(ln)
                if cells(lines[i + 1]) != want:
                    mism.append((i + 2, cells(lines[i + 1]), want, "delimiter"))
                j = i + 2
                while j < len(lines) and lines[j].lstrip().startswith("|"):
                    rows += 1
                    n = cells(lines[j])
                    if n != want:
                        mism.append((j + 1, n, want, "ADDED" if (j + 1) in added else "old"))
                    j += 1
                i = j
                continue
            i += 1
        print(f"{rel}: tables={tables} body_rows={rows} mismatched={len(mism)}")
        for no, n, want, tag in mism:
            print(f"   :{no} cells={n} header={want} [{tag}]")
        long = [(no, len(t)) for no, t in sorted(added.items()) if len(t) > 512]
        print(f"   added lines={len(added)} over_512={long}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
