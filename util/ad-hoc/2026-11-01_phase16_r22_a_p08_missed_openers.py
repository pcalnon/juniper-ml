# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22A (replay and re-derivation of round 21's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p08_missed_openers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R22A probe 08: continuation lines of round 21's GROW blocks that CommonMark/GFM could read as opening a
block, by rules the builder's ``OPENS`` does not hold: a bare ``>`` (no space), ``<`` (an HTML block), a fence
(three backticks or tildes), a setext underline (a line of only ``=`` or only ``-``), a thematic break, an ordered
list item that starts at 1, and a tab after ``#``.

Usage: python3 p08_missed_openers.py <pass.py> <spec_src.txt>
"""

import importlib.util
import re
import sys
from pathlib import Path

CHECKS = [
    ("bare >", re.compile(r">(?! )")),
    ("html <", re.compile(r"<[A-Za-z!/?]")),
    ("fence", re.compile(r"(```|~~~)")),
    ("setext/thematic", re.compile(r"(=+|-+|\*\s*\*\s*\*[\s*]*|_\s*_\s*_[\s_]*)\s*$")),
    ("ordered 1", re.compile(r"1[.)]( |$)")),
    ("hash tab", re.compile(r"#{1,6}\t")),
]


def prefix(tok):
    return "> " if tok == "q" else " " * int(tok)


def main():
    spec = importlib.util.spec_from_file_location("pass21", sys.argv[1])
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    blocks = [ln[3:].partition(" | ")[0].split() for ln in Path(sys.argv[2]).read_text(encoding="utf-8").split("\n") if ln.startswith("@@ ")]
    hits = 0
    for k, (head, (path, _old, new)) in enumerate(zip(blocks, mod.SUBS)):
        if head[0] != "GROW":
            continue
        rest = prefix(head[5])
        for i, ln in enumerate(new.split("\n")[1:], 2):
            body = ln[len(rest):]
            for name, rx in CHECKS:
                if rx.match(body):
                    hits += 1
                    print(f"sub {k} {head[1]} new line {i}: {name}: {body[:60]!r}")
    print(f"{hits} hit(s)")


if __name__ == "__main__":
    main()
