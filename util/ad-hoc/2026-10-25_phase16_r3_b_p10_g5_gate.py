#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3B (adversarial on round 2's changes, the handoff chain and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p10_g5_gate.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R3B: run the freeze's G5 gate (util/home_path_literal_check.py at 5b6fdb57) in file mode over every
changed util/ file of the branch, rooted at the extracted 5b6fdb57 tree, plus a planted control."""
import shutil
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT = BASE / "out"
ROOT = BASE / "tree_5b6f"
(ROOT / "conf").mkdir(exist_ok=True)
shutil.copyfile(OUT / "home_path_literal_baseline.json", ROOT / "conf" / "home_path_literal_baseline.json")
gate = ROOT / "util" / "home_path_literal_check.py"
shutil.copyfile(OUT / "home_path_literal_check.py", gate)
names = [p for p in (OUT / "names_f694_5b6f.txt").read_text().split() if p.startswith(("util/", "scripts/", ".github/"))]
print("changed files in scope:", len(names))
r = subprocess.run([sys.executable, "-B", str(gate), "--root", str(ROOT), *names], capture_output=True, text=True, cwd=ROOT)
print("exit", r.returncode)
print("\n".join(r.stdout.splitlines()[-6:]))
print(r.stderr[-800:])
# control: plant one literal in a copy of a changed probe and re-run on that file alone
plant = ROOT / "util" / "ad-hoc" / "2026-10-24_phase16_r2_zz_planted_control.py"
plant.write_text("X = '/home/" + "pcalnon/x'\n", encoding="utf-8")
r2 = subprocess.run([sys.executable, "-B", str(gate), "--root", str(ROOT), str(plant.relative_to(ROOT))], capture_output=True, text=True, cwd=ROOT)
print("control exit", r2.returncode, "|", r2.stdout.splitlines()[-1] if r2.stdout else r2.stderr[-200:])
plant.unlink()
