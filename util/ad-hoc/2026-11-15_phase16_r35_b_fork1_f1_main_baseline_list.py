#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'fork1/f1_main_baseline_list.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 (Lane 16P-R35B): write ``catin_mainbl.txt``, a ``git cat-file --batch`` input naming every file
main's G-TMP baseline (the copy ``tmp_path_literal_baseline_main.json``) lists, at the rev given."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
rev = sys.argv[1]
files = json.loads((HERE / "tmp_path_literal_baseline_main.json").read_text())["files"]
(HERE / "catin_mainbl.txt").write_text("".join(f"{rev}:{p}\n" for p in sorted(files)))
print(f"{len(files)} files, {sum(files.values())} lines listed")
