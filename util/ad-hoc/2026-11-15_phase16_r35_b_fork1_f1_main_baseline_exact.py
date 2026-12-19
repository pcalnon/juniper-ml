#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'fork1/f1_main_baseline_exact.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 (Lane 16P-R35B): is main's G-TMP baseline exact on main itself?

Splits ``batch_mainbl.bin`` (``git cat-file --batch`` of ``catin_mainbl.txt``, every file the baseline lists, at
main's head) into ``tree_mainbl/``, noting any path missing at that rev, then runs the COPY of main's checker in
named-files mode on them with the copy of main's baseline. Its NOTE lines (``:228-229``) are entries whose count is
above the file's, which a regeneration would lower; FAIL lines would be counts above the baseline.
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
data = (HERE / "batch_mainbl.bin").read_bytes()
names = [ln.split(":", 1)[1] for ln in (HERE / "catin_mainbl.txt").read_text().splitlines() if ln]
root = HERE / "tree_mainbl"
pos, present, missing = 0, [], []
for name in names:
    nl = data.index(b"\n", pos)
    header = data[pos:nl].decode()
    if header.endswith(" missing"):
        missing.append(name)
        pos = nl + 1
        continue
    _sha, typ, size = header.split()
    size = int(size)
    body = data[nl + 1 : nl + 1 + size]
    pos = nl + 1 + size + 1
    out = root / name
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(body)
    present.append(name)
assert pos == len(data)
print(f"listed {len(names)}, present at main {len(present)}, missing {len(missing)}: {missing[:10]}")
proc = subprocess.run([sys.executable, "-I", "-B", str(HERE / "tmp_path_literal_check_main.py"), "--root", str(root), "--baseline", str(HERE / "tmp_path_literal_baseline_main.json"), *[str(root / n) for n in present]], capture_output=True, text=True, check=False)
notes = [ln for ln in proc.stdout.splitlines() if ln.startswith("NOTE")]
fails = [ln for ln in proc.stdout.splitlines() if ln.startswith("FAIL")]
print(f"checker exit {proc.returncode}; FAIL {len(fails)}; NOTE {len(notes)}")
for ln in notes[:20]:
    print("  ", ln)
print([ln for ln in proc.stdout.splitlines() if ln.startswith("summary")])
