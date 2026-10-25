#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2B (adversarial on round 1's changes, the handoff chain and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p12_codeql_prescreen.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2B probe 12: run the freeze's CodeQL prescreen (util/ad-hoc/2026-10-05_codeql_python_prescreen.py at
486e05ba, extracted to tree486/) over every .py file the branch changes (names_only_f694_486.txt), plus a planted
positive control (a copy of one probe with an unclosed open() and an unused import appended) that must draw alerts.
"""
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE / "tree486"
SCREEN = ROOT / "util" / "ad-hoc" / "2026-10-05_codeql_python_prescreen.py"
names = [n for n in (HERE / "names_only_f694_486.txt").read_text().splitlines() if n.endswith(".py")]
files = [str(ROOT / n) for n in names if (ROOT / n).is_file()]
print(f".py files changed by the branch: {len(names)}; present in extraction: {len(files)}")
proc = subprocess.run([sys.executable, "-I", str(SCREEN)] + files, capture_output=True, text=True, cwd=str(ROOT))
out = proc.stdout.strip().splitlines()
print(f"prescreen exit {proc.returncode}; output lines {len(out)}")
for ln in out[-6:]:
    print("   ", ln[:220])

canary_dir = HERE / "prescreen_canary"
if canary_dir.exists():
    shutil.rmtree(canary_dir)
canary_dir.mkdir()
src = Path(files[0])
canary = canary_dir / ("canary_" + src.name)
canary.write_text(src.read_text() + "\nimport os  # canary\nfh = open(__file__)\n")
proc2 = subprocess.run([sys.executable, "-I", str(SCREEN), str(canary)], capture_output=True, text=True, cwd=str(ROOT))
print(f"canary exit {proc2.returncode}; lines:")
for ln in proc2.stdout.strip().splitlines()[-4:]:
    print("   ", ln[:220])
