#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'g5cq/diff_refix.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2A (fork g5cq): show how fix_file(reconstruction) differs from the archived probe, for one file."""
import difflib
import importlib.util
import sys
from pathlib import Path

BASE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad/lane16PR2A/g5cq")
spec = importlib.util.spec_from_file_location("cqfix", BASE / "2026-10-24_phase16_probes_codeql_fixes.py")
fx = importlib.util.module_from_spec(spec)
sys.modules["cqfix"] = fx
spec.loader.exec_module(fx)
name = sys.argv[1]
orig = BASE / "orig" / name
arch = (BASE / "t486" / "util" / "ad-hoc" / name).read_text(encoding="utf-8")
alerts = fx.prescreen([orig])
print("alerts:", alerts)
refixed = fx.fix_file(orig, alerts)
for ln in difflib.unified_diff(arch.split("\n"), refixed.split("\n"), "archive", "refixed", lineterm="", n=1):
    print(ln)
