#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3B (adversarial on round 2's changes, the handoff chain and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p11_codeql_prescreen.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R3B: run the freeze's CodeQL prescreen over every .py file the branch changes (5b6fdb57 tree), with a
canary file that must draw alerts."""
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT = BASE / "out"
ROOT = BASE / "tree_5b6f"
pre = ROOT / "util" / "ad-hoc" / "2026-10-05_codeql_python_prescreen.py"
names = [p for p in (OUT / "names_f694_5b6f.txt").read_text().split() if p.endswith(".py")]
files = [str(ROOT / p) for p in names if (ROOT / p).exists()]
print(".py files changed:", len(names), "present in the extracted tree:", len(files))
r = subprocess.run([sys.executable, "-B", str(pre), *files], capture_output=True, text=True)
lines = [ln for ln in r.stdout.splitlines() if ln.strip()]
alerts = [ln for ln in lines if ": " in ln and ln.split(":")[1].strip().isdigit()]
print("exit", r.returncode, "alert lines:", len(alerts))
for ln in alerts[:20]:
    print("  ", ln[:200])
print("tail:", lines[-3:] if lines else r.stderr[-300:])
canary = BASE / "canary_codeql.py"
canary.write_text("import os\nimport sys\n\nX = open('a').read()\nprint(sys.argv)\n", encoding="utf-8")
r2 = subprocess.run([sys.executable, "-B", str(pre), str(canary)], capture_output=True, text=True)
print("canary:", [ln for ln in r2.stdout.splitlines() if ln.strip()][:5])
canary.unlink()
