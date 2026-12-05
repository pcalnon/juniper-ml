#!/usr/bin/env python
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15A (replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-o re-archive) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p17_reflow.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15A probe p17: for each short line the pass added (p16), print the two lines as frozen at 216b4985 and a
greedy re-wrap of their words into lines of at most the file's wrap, keeping the first line's indentation, so the fix
can be applied as an exact substitution. Reads gitobj/216/. Writes nothing.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE / "gitobj" / "216"
L = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
H = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md"
P = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md"
CASES = [(L, 120, 13504), (L, 120, 15212), (L, 120, 15225), (L, 120, 15242), (L, 120, 15292), (L, 120, 15298), (L, 120, 15438), (H, 120, 127), (H, 120, 280), (H, 120, 294), (H, 120, 310), (H, 120, 384), (H, 120, 440), (P, 140, 546), (P, 140, 561)]


def rewrap(indent, words, wrap):
    out, cur = [], indent
    for w in words:
        cand = (cur + " " + w) if cur.strip() else (cur + w)
        if len(cand) <= wrap or not cur.strip():
            cur = cand
        else:
            out.append(cur)
            cur = indent + w
    out.append(cur)
    return out


def main():
    for rel, wrap, n in CASES:
        lines = (BASE / rel).read_text(encoding="utf-8").split("\n")
        a, b = lines[n - 1], lines[n]
        indent = a[: len(a) - len(a.lstrip())]
        new = rewrap(indent, (a.strip() + " " + b.strip()).split(" "), wrap)
        print(f"== {rel.split('/')[-1][:40]} :{n}-{n + 1}  ({len(a)}, {len(b)} -> {', '.join(str(len(x)) for x in new)})")
        print("OLD:")
        print(a)
        print(b)
        print("NEW:")
        for x in new:
            print(x)
    return 0


if __name__ == "__main__":
    sys.exit(main())
