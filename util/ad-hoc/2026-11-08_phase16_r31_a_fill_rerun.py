#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'fill_rerun.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Rerun the archived r30_fill_facts.py (its body, header stripped) in fillroot/ on copies of the two templates, with
the KEY=value pairs fill_extract.py recovered, then compare its two outputs with round 30's filled sources byte for
byte. Run from this lane's scratch directory."""
import shutil
import subprocess  # nosec B404
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE / "fillroot"
ORCH30 = HERE.parent.parent / "phase16-round30/orch"
orch = ROOT / "tmp/phase16-round30/orch"
orch.mkdir(parents=True, exist_ok=True)
for name in ("r30_record_src_tmpl.txt", "r30_archive_src_tmpl.txt"):
    shutil.copyfile(ORCH30 / name, orch / name)
tool = ROOT / "fill_facts.py"
shutil.copyfile(HERE / "fill_body.py", tool)
pairs = [ln for ln in (HERE / "fill_values.txt").read_text(encoding="utf-8").split("\n") if ln]
r = subprocess.run([sys.executable, "-B", str(tool), *pairs], cwd=ROOT, capture_output=True, text=True, check=False)  # nosec B603
print("exit", r.returncode, r.stdout.strip(), r.stderr.strip())
for name in ("r30_record_src.txt", "r30_archive_src.txt"):
    same = (orch / name).read_bytes() == (ORCH30 / name).read_bytes()
    print(name, "SAME" if same else "DIFFERENT")
