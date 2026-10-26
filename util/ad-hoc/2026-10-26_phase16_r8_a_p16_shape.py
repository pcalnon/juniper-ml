#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8A (replay and re-derivation of round 7's pass, records, probes and gate helpers) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p16_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R8A probe 16: table shape and line length, independently of the orchestrator's counter.

1. Every table (a run of lines whose left-stripped text starts with '|') in each file, its rows' cell counts against
   its header under two rules: GFM's (split on every '|' not escaped by a backslash, backticks or not) and the
   orchestrator counter's (pipes inside backticks do not split). Prints rows that differ under either rule, and
   whether each such row is one the pass added.
2. Lines the pass added (from a `git diff -U0` file) longer than 512 characters.

usage: p16_shape.py <diff -U0 file> <tree root> <repo path> [<repo path> ...]
"""

import re
import sys
from pathlib import Path


def gfm_cells(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return len(re.split(r"(?<!\\)\|", s))


def tick_cells(line):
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
    return len(out)


def added_lines(diff_path):
    added, cur = {}, None
    for line in Path(diff_path).read_text(encoding="utf-8").split("\n"):
        if line.startswith("+++ b/"):
            cur = line[6:]
            added.setdefault(cur, [])
        elif line.startswith("+") and not line.startswith("+++") and cur:
            added[cur].append(line[1:])
    return added


def main():
    added = added_lines(sys.argv[1])
    root = Path(sys.argv[2])
    total_tables = total_rows = 0
    for rp in sys.argv[3:]:
        lines = (root / rp).read_text(encoding="utf-8").split("\n")
        new = set(added.get(rp, []))
        hdr_g = hdr_t = None
        for i, line in enumerate(lines, 1):
            if line.lstrip().startswith("|"):
                g, t = gfm_cells(line), tick_cells(line)
                if hdr_g is None:
                    hdr_g, hdr_t = g, t
                    total_tables += 1
                    continue
                total_rows += 1
                if g != hdr_g or t != hdr_t:
                    print(f"{rp}:{i}: gfm {g}/{hdr_g} tick {t}/{hdr_t} added_by_pass={line in new}")
            else:
                hdr_g = hdr_t = None
        long_new = [(len(x), x[:60]) for x in added.get(rp, []) if len(x) > 512]
        for n, head in long_new:
            print(f"{rp}: ADDED LINE over 512: {n} chars: {head!r}")
    print(f"tables {total_tables}, body rows {total_rows}")
    print("added lines per file:", {k.split('/')[-1][:40]: len(v) for k, v in added.items()})
    print("longest added line:", max((len(x), k.split('/')[-1][:40]) for k, v in added.items() for x in v))


if __name__ == "__main__":
    sys.exit(main())
