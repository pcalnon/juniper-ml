#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4B (adversarial on round 3's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p22_replay_pass.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4B probe 22: replay round 3's pass on 5b6fdb57's files and compare the result with 45f3281f's.

Extracts pass_inputs_5b6f.tar into replay/ (the pass reads paths relative to its cwd), runs the freeze's
round-3 corrections script there with --check and then for real, and compares every resulting file with the
same path in pass_outputs_45f3.tar byte for byte. Writes only under replay/.
"""
import subprocess
import sys
import tarfile
from pathlib import Path

D = Path(sys.argv[1])
R = D / "replay"
R.mkdir(exist_ok=True)
with tarfile.open(D / "freeze/pass_inputs_5b6f.tar") as t:
    t.extractall(R, filter="data")
script = D / "freeze/round3_corrections.py"
for args in (["--check"], []):
    p = subprocess.run([sys.executable, "-I", "-B", str(script), *args], cwd=R, capture_output=True, text=True)
    print("run", args or "[apply]", "exit", p.returncode, (p.stdout + p.stderr).strip()[:400])
same = diff = 0
with tarfile.open(D / "freeze/pass_outputs_45f3.tar") as t:
    for m in t.getmembers():
        if not m.isfile():
            continue
        want = t.extractfile(m).read()
        got = (R / m.name).read_bytes()
        if want == got:
            same += 1
        else:
            diff += 1
            print("DIFFERS:", m.name)
print(f"byte-identical to 45f3281f: {same}; differing: {diff}")
p = subprocess.run([sys.executable, "-I", "-B", str(script)], cwd=R, capture_output=True, text=True)
print("second run exit", p.returncode, (p.stdout + p.stderr).strip()[:200])
