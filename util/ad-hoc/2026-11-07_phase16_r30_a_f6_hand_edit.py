# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f6/hand_edit.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Apply round 29's recorded hand edit to the scratch copy of win_check (fixer_test/): replace its line 114, the
no-effect statement, by the archived copy's commented line 115 (the fixer's rename of ``ind`` happens on the line
before, not on this one). Prints the old and new line's first words.

Usage: python3 -I hand_edit.py <scratch win_check copy> <archived win_check>
"""

import sys
from pathlib import Path


def main():
    scratch, arch = Path(sys.argv[1]), Path(sys.argv[2])
    lines = scratch.read_text(encoding="utf-8").split("\n")
    new = arch.read_text(encoding="utf-8").split("\n")[114]
    if "if False else None" not in lines[113] or not new.lstrip().startswith("# Disabled by round 29's orchestrator"):
        raise SystemExit("unexpected lines")
    print("old:", lines[113].strip()[:60])
    print("new:", new.strip()[:60])
    lines[113] = new
    scratch.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
