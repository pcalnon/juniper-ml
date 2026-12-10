#!/usr/bin/env python3
# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36B (adversarial on round 36's pre-launch pass and round 35's changes where they stand at b35c3e5e: the slip's paragraph, the gates clause, what was recorded and dropped, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing resume, the precedent and the budget, the recipe, the G5 account, C6 and O13, what lands next, whether round 35 got answered, and its record) (lane 'b').
# Its own probe, copied from the lane's scratch path 'forkF1/f1_supersedes_count.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: head -> _head.
"""Fork F1 of Lane 16P-R36B: count the handoff names in h1025's Supersedes line at b35c3e5e (x_b35c/h1025.md),
split into the PORTED part and the round-handoff part ("the thirty-seven round handoffs, ... which each carry a
SUPERSEDED banner"), and compare with a listing of the tree's handoff files (a file of `git ls-tree --name-only`
output given as argv[1]).  Prints counts and names only.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = HERE.parent / "x_b35c" / "h1025.md"


def main():
    text = " ".join(H.read_text(encoding="utf-8").split())
    i = text.find("round handoffs, ")
    j = text.find("which each carry a SUPERSEDED banner", i)
    seg = text[i:j]
    names = re.findall(r"`(HANDOFF_[^`]+\.md)`", seg)
    print(f"round handoffs named: {len(names)}, distinct {len(set(names))}")
    _head = text[max(0, i - 400):i]
    print("phrase before:", re.findall(r"the [a-z-]+ round handoffs", text[i - 40:i + 20]))
    tree = set(Path(x.strip()).name for x in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if x.strip())
    phase16 = sorted(n for n in tree if re.match(r"HANDOFF_2026-1[01]-\d\d_canopy-phase16-round", n))
    print(f"tree's canopy-phase16-round* handoffs: {len(phase16)}")
    print("named but not in tree:", sorted(set(names) - tree))
    print("in tree but not named:", sorted(set(phase16) - set(names)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
