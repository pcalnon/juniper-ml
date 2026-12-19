#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14A (replay and re-derivation of round 13's pass, records, probes, the G5 tool's three new refusals and the archive of round 12's rebuild check) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p13_gfm_cells.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R14A p13: the seven pass files' tables at c5bb0300 counted by GitHub's rule (every '|' not escaped as
'\\|' splits a cell, inside a code span too), beside the backtick-aware count p12 and the orchestrator's tool use.
Reports rows whose GFM count differs from their header's, and whether cc2bd0ba has the same row (pre-existing)."""

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("p12", HERE / "p12_shape.py")
p12 = importlib.util.module_from_spec(spec)
sys.modules["p12"] = p12
spec.loader.exec_module(p12)


def gfm_cells(row):
    s = row.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    count, i = 1, 0
    while i < len(s):
        if s[i] == "\\" and i + 1 < len(s):
            i += 2
            continue
        if s[i] == "|":
            count += 1
        i += 1
    return count


def main():
    total_rows = 0
    for rel in p12.FILES:
        b = (p12.B / rel).read_text(encoding="utf-8").splitlines()
        a = set((p12.A / rel).read_text(encoding="utf-8").splitlines())
        diffs = []
        for start, rows in p12.tables(b):
            h = gfm_cells(rows[0])
            for k, r in enumerate(rows[1:], 1):
                total_rows += 1
                if gfm_cells(r) != h:
                    diffs.append((start + k + 1, gfm_cells(r), h, "pre-existing" if r in a else "NEW IN ROUND 13"))
        print(f"{rel.rsplit('/', 1)[-1]}: GFM-mismatched rows {len(diffs)} {diffs[:8]}")
    print("rows checked:", total_rows)


if __name__ == "__main__":
    main()
