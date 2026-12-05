#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'g5cq/edits1010_vs_g5.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2A (fork g5cq): do the 2026-10-10 CodeQL fixer's recorded EDITS (old, new) still locate in the 70
G5-rewritten probes? For each edit on a rewritten file: count(new) in 3050eaec's copy and in 486e05ba's copy, and
whether either string holds the home needle (an edit spanning a rewritten line would no longer reverse directly)."""
import importlib.util
import sys
import types
from pathlib import Path

BASE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad/lane16PR2A/g5cq")
# stub pyflakes (only imported, not called, when reading EDITS)
pf = types.ModuleType("pyflakes")
api = types.ModuleType("pyflakes.api")
api.check = lambda *a, **k: 0
rep = types.ModuleType("pyflakes.reporter")
rep.Reporter = object
sys.modules.update({"pyflakes": pf, "pyflakes.api": api, "pyflakes.reporter": rep})
spec = importlib.util.spec_from_file_location("fix1010", BASE / "t486" / "util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
NEEDLE = "/home/" + "pcalnon"
seventy = {line.split("\t", 1)[1].split("/")[-1] for line in (BASE / "namestatus.txt").read_text().splitlines() if "2026-10-10_phase12_r" in line}
touched = 0
issues = []
for suffix, edits in m.EDITS.items():
    name = m.PREFIX + suffix
    if name not in seventy:
        continue
    touched += 1
    a = (BASE / "t3050" / "util/ad-hoc" / name).read_text()
    b = (BASE / "t486" / "util/ad-hoc" / name).read_text()
    for old, new, kind in edits:
        if NEEDLE in old or NEEDLE in new:
            issues.append((name, kind, "needle in edit text"))
        ca, cb = a.count(new) if new else None, b.count(new) if new else None
        if new and (ca != 1 or cb != 1):
            issues.append((name, kind, f"count(new) 3050={ca} 486={cb}"))
print("2026-10-10 EDITS entries on G5-rewritten probes:", touched)
print("issues:", issues if issues else "none")
