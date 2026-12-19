#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'cmp_moved.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compare the move tool's replay output (moveroot/tmp/phase16-round30/o/) with round 30's o/ copies and print a
unified diff for each file that differs. Paths are fixed; run from this lane's scratch directory."""
import difflib
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPLAY = HERE / "moveroot/tmp/phase16-round30/o"
O = HERE.parent.parent / "phase16-round30/o"
for name in ("r30_build_pass.py", "r30_fill_facts.py", "r30_rebuild_and_gate.bash", "r30_replace_lines.py",
             "r30_spec_build.py", "r30_test_builder.py"):
    a = (REPLAY / name).read_text(encoding="utf-8")
    b = (O / name).read_text(encoding="utf-8")
    if a == b:
        print(f"SAME {name}")
        continue
    print(f"DIFF {name}")
    for line in difflib.unified_diff(a.splitlines(), b.splitlines(), "replayed", "o", lineterm="", n=1):
        print("   ", line[:400])
