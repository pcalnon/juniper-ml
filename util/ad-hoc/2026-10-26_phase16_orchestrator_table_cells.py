#!/usr/bin/env python
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-26
# Status      : ad-hoc — Phase 16's orchestrator gate helper; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
"""Count the cells of every markdown table row (pipes outside backticks) and report rows whose count differs from their
table's header row.

Phase 16's round passes run it on every file they touch: a substitution that ends at a cell's ``|`` splices table rows
(round 4 of Phase 16's review). Rounds 4 to 6 ran it from the orchestrator's tmpfs scratchpad; round 7 moved it here
(Lane 16P-R7B's MINOR 5), its logic unchanged.

    python3 util/ad-hoc/2026-10-26_phase16_orchestrator_table_cells.py <file.md> [<file.md> ...]
"""
import sys
from pathlib import Path


def cells(line):
    out, cur, tick = [], "", False
    for ch in line.strip().strip("|"):
        if ch == "`":
            tick = not tick
        if ch == "|" and not tick:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    return out


def main(paths):
    for p in paths:
        lines = Path(p).read_text(encoding="utf-8").splitlines()
        header = None
        bad = 0
        for i, line in enumerate(lines, 1):
            if line.startswith("|"):
                n = len(cells(line))
                if header is None:
                    header = n
                elif n != header:
                    bad += 1
                    print(f"{p}:{i}: {n} cells, header {header}: {line[:90]!r} ... {line[-90:]!r}")
            else:
                header = None
        print(f"{p}: {bad} mismatched rows")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
