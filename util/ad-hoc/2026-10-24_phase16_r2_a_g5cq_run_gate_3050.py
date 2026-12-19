#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'g5cq/run_gate_3050.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2A (fork g5cq): the G5 gate (486e05ba's copy, same baseline) on the 70 probes as 3050eaec held them,
named-files form: the control showing the rewrite was needed (expect FAIL on all 70, 77 literal lines)."""
import importlib.util
import sys
from pathlib import Path

BASE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad/lane16PR2A/g5cq")
spec = importlib.util.spec_from_file_location("hplc", BASE / "home_path_literal_check.py")
mod = importlib.util.module_from_spec(spec)
sys.modules["hplc"] = mod
spec.loader.exec_module(mod)
seventy = [line.split("\t", 1)[1] for line in (BASE / "namestatus.txt").read_text().splitlines() if "2026-10-10_phase12_r" in line]
root = BASE / "t3050"
rc = mod.main(["--root", str(root), "--baseline", str(BASE / "scope486" / "conf" / "home_path_literal_baseline.json")] + [str(root / n) for n in seventy])
print("exit", rc)
