#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 6, Lane 16P-R6A (replay and re-derivation of round 5's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p08_map_tokens.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R6A probe 08: map resolved full shas back to the tokens (and ledger lines/sections) that named them.

Usage: p08_map_tokens.py <file.md> <tokens.txt> <resolved.txt>
"""
import re
import sys
from pathlib import Path

TOK = re.compile(r"(?<![0-9A-Za-z])([0-9a-f]{7,40})(?![0-9A-Za-z])")


def main() -> int:
    md, toks_f, res_f = sys.argv[1:4]
    toks = [t for t in Path(toks_f).read_text().split() if t]
    res = [r for r in Path(res_f).read_text().split() if r]
    lines = Path(md).read_text(encoding="utf-8").splitlines()
    section = "(none)"
    sec = []
    for ln in lines:
        if ln.startswith("## "):
            section = ln[3:60]
        sec.append(section)
    for r in res:
        ts = [t for t in toks if r.startswith(t)]
        nos = []
        for no, ln in enumerate(lines, 1):
            if any(m.group(1) in ts for m in TOK.finditer(ln)):
                nos.append(no)
        secs = sorted({sec[n - 1][:40] for n in nos})
        print(f"{r} tokens={ts} lines={nos[:8]} sections={secs}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
