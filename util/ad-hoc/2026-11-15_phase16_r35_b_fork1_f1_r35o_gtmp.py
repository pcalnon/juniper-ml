#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'fork1/f1_r35o_gtmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 (Lane 16P-R35B): how many G-TMP lines would round 35's own tools add once archived under util/ad-hoc/?

Copies (read-only source) each ``.py`` and ``.bash`` file of ``tmp/phase16-round35/o/`` into
``r35o_tree/util/ad-hoc/2026-11-15_phase16_r35_o_<name>`` beside this script, then runs the COPY of main's
checker in named-files mode on the copies with the copy of main's baseline (which lists none of them).
An estimate of one class of round 35's files only: the lanes' probes and any pass are not counted.
"""
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent.parent / "o"
root = HERE / "r35o_tree"
dest = root / "util" / "ad-hoc"
dest.mkdir(parents=True, exist_ok=True)
copied = []
for p in sorted(SRC.iterdir()):
    if p.is_file() and p.suffix in (".py", ".bash"):
        q = dest / f"2026-11-15_phase16_r35_o_{p.name}"
        shutil.copyfile(p, q)
        copied.append(q)
proc = subprocess.run([sys.executable, "-I", "-B", str(HERE / "tmp_path_literal_check_main.py"), "--root", str(root), "--baseline", str(HERE / "tmp_path_literal_baseline_main.json"), *map(str, copied)], capture_output=True, text=True, check=False)
fails = [ln for ln in proc.stdout.splitlines() if ln.startswith("FAIL")]
print(f"copied {len(copied)}; checker exit {proc.returncode}; {[ln for ln in proc.stdout.splitlines() if ln.startswith('summary')]}")
for ln in fails:
    print("  ", ln[:160])
