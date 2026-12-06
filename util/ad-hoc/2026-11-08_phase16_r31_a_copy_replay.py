#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'copy_replay.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Replay r30_copy_tools.py's two substitutions (phase16-round29 -> phase16-round30, r29_ -> r30_) on round 29's
tools in memory and compare each result with round 30's pre-move copy (orch/pre_move/) where one exists, else with
round 30's o/ copy; print SAME or a unified diff. Writes nothing. Run from this directory."""
import difflib
from pathlib import Path

HERE = Path(__file__).resolve().parent
T = HERE.parent.parent
SRC = T / "phase16-round29/o"
PRE = T / "phase16-round30/orch/pre_move"
O = T / "phase16-round30/o"
PAIRS = (("phase16-round29", "phase16-round30"), ("r29_", "r30_"))
names = sorted(p for p in SRC.iterdir() if p.name.startswith("r29_") and p.suffix in (".py", ".bash") and p.name != "r29_copy_tools.py")
same = diff = 0
for src in names:
    dst = "r30_" + src.name[len("r29_"):]
    text = src.read_text(encoding="utf-8")
    for a, b in PAIRS:
        text = text.replace(a, b)
    target = PRE / dst if (PRE / dst).exists() else O / dst
    where = "pre_move" if target.parent == PRE else "o"
    have = target.read_text(encoding="utf-8")
    if have == text:
        same += 1
        print(f"SAME {dst} ({where})")
        continue
    diff += 1
    print(f"DIFF {dst} ({where})")
    for ln in difflib.unified_diff(text.splitlines(), have.splitlines(), "copy-replayed", where, lineterm="", n=0):
        print("    " + ln[:300])
print(f"{same} same, {diff} differ, of {len(names)}")
