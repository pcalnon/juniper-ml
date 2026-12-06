#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2B (adversarial on round 1's changes, the handoff chain and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p06_g5_control_and_baseline.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2B probe 06: positive control for probe 05, and the baseline's composition.

1. Takes the first three baseline entries that exist in tree486/ and counts their unpragma'd needle lines:
   the direct scan must find a non-zero count there (so probe 05's zero could have been non-zero).
2. Runs the gate on a planted copy of one rewritten 2026-10-10 probe with one literal line appended: it must FAIL.
3. Reports how many baseline entries are 2026-10-04/05 (Phase 10) and 2026-10-0[5-8] (Phase 11) probes, and
   whether any 2026-10-10_ or 2026-10-2x phase16 file is listed.
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE / "tree486"
NEEDLE = ("/home/" + "pcalnon").encode()
base = json.loads((ROOT / "conf" / "home_path_literal_baseline.json").read_text())["files"]
print(f"baseline entries: {len(base)}, total lines {sum(base.values())}")

shown = 0
for rel, n in base.items():
    p = ROOT / rel
    if p.is_file():
        cnt = sum(1 for raw in p.read_bytes().split(b"\n") if NEEDLE in raw and b"home-path-literal: allow" not in raw)
        print(f"   control {rel}: baseline {n}, direct scan {cnt}")
        shown += 1
        if shown == 3:
            break

# planted copy
plant_root = HERE / "plant_root"
if plant_root.exists():
    shutil.rmtree(plant_root)
(plant_root / "util" / "ad-hoc").mkdir(parents=True)
(plant_root / "conf").mkdir()
shutil.copy(ROOT / "conf" / "home_path_literal_baseline.json", plant_root / "conf" / "home_path_literal_baseline.json")
src = sorted((ROOT / "util" / "ad-hoc").glob("2026-10-10_phase12_r1_*.py"))[0]
dst = plant_root / "util" / "ad-hoc" / src.name
dst.write_bytes(src.read_bytes() + b"\nW_PLANTED = \"" + NEEDLE + b"/x\"\n")
proc = subprocess.run([sys.executable, "-I", str(HERE / "home_path_literal_check.py"), "--root", str(plant_root), str(dst)], capture_output=True, text=True)
print(f"planted control on {src.name}: exit {proc.returncode}; {proc.stdout.splitlines()[-2] if len(proc.stdout.splitlines()) > 1 else proc.stdout}")

p10 = [r for r in base if re.match(r"util/ad-hoc/2026-10-0[45]_", r)]
p11 = [r for r in base if re.match(r"util/ad-hoc/2026-10-0[5678]_", r)]
p1010 = [r for r in base if "2026-10-10_" in r]
p16 = [r for r in base if "phase16" in r or r.startswith("util/ad-hoc/2026-10-2")]
print(f"baseline entries dated 2026-10-04/05: {len(p10)}; dated 2026-10-05..08: {len(p11)}")
print(f"baseline entries dated 2026-10-10: {len(p1010)}; dated 2026-10-2x or phase16: {len(p16)}")
for r in p16[:20]:
    print("   ", r, base[r])
