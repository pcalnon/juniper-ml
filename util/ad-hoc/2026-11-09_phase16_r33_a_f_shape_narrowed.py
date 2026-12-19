# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_shape/narrowed.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For a window of a file at 36ef1019, find the width the spec builder's rule wrapped it at, and why a wider wrap was
refused (Lane 16P-R33A, shape fork, item 7: is a flagged short line the builder's narrower retry?).

Joins lines a..b as the builder does (first line after ``first``, the rest after ``rest``, stripped), wraps at each
width from ``top`` down to ``top - 10`` with the archived builder's ``wrap()``, and prints for each width whether the
wrap reproduces the file's lines and which continuation line, if any, opens a block (the builder's ``opens()``).

Usage: python3 -B narrowed.py <builder.py> <file> <a> <b> <first> <rest> <top>
"""

import importlib.util
import sys
from pathlib import Path


def main():
    spec = importlib.util.spec_from_file_location("bld", sys.argv[1])
    bld = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bld)
    lines = Path(sys.argv[2]).read_text(encoding="utf-8").split("\n")
    a, b = int(sys.argv[3]), int(sys.argv[4])
    first, rest, top = bld.prefix(sys.argv[5]), bld.prefix(sys.argv[6]), int(sys.argv[7])
    win = lines[a - 1:b]
    text = " ".join([win[0][len(first):].strip()] + [ln[len(rest):].strip() for ln in win[1:]])
    for w in range(top, top - 11, -1):
        out = bld.wrap(text, w, first, rest)
        bad = [(k, ln[len(rest):][:30]) for k, ln in enumerate(out[1:], 2) if bld.opens(ln[len(rest):], rest)]
        print(f"width {w}: reproduces={out == win} lines={len(out)} opens={bad[:3]}")
        if out == win:
            break


if __name__ == "__main__":
    main()
