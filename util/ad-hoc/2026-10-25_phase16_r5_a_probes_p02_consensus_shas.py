#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 5, Lane 16P-R5A (replay and re-derivation of round 4's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p02_consensus_shas.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""List the hex tokens (7-40 chars, in backticks) each phase's Consensus record cites, for Phases 9 to 16.

Usage: p02_consensus_shas.py LEDGER [OUTDIR]
Writes OUTDIR/consensus_phase<N>.md (the section text) when OUTDIR is given.
"""
import re
import sys
from pathlib import Path

HEX = re.compile(r"`([0-9a-f]{7,40})`")


def main():
    text = Path(sys.argv[1]).read_text(encoding="utf-8")
    outdir = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    lines = text.splitlines()
    phase = None
    sections = {}
    cur = None
    for i, line in enumerate(lines, 1):
        m = re.match(r"^## Phase (\d+) ", line)
        if m:
            phase = int(m.group(1))
            cur = None
            continue
        if line.startswith("## "):
            phase = None
            cur = None
            continue
        if line.startswith("### "):
            if phase is not None and line.startswith("### Consensus record"):
                cur = phase
                sections.setdefault(cur, []).append((i, line))
            else:
                cur = None
            continue
        if cur is not None:
            sections[cur].append((i, line))
    for ph in sorted(sections):
        if ph < int(__import__("os").environ.get("P02_MIN", "9")):
            continue
        body = sections[ph]
        toks = []
        for ln, line in body:
            for t in HEX.findall(line):
                toks.append((t, ln))
        seen = {}
        for t, ln in toks:
            seen.setdefault(t, []).append(ln)
        print(f"Phase {ph}: lines {body[0][0]}-{body[-1][0]}, {len(seen)} distinct hex tokens")
        for t, lns in seen.items():
            print(f"   {t}  lines {lns[:6]}{' ...' if len(lns) > 6 else ''}")
        if outdir:
            (outdir / f"consensus_phase{ph}.md").write_text("\n".join(f"{ln}: {l}" for ln, l in body) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
