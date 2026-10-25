#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'g5cq/run_gate.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2A (fork g5cq): run util/home_path_literal_check.py (486e05ba's copy) over the freeze's scope.

The gate's whole-scope mode calls `git ls-files` in --root; the scratch root is not a git checkout, so
`tracked()` is replaced by the freeze's own tracked list (`git ls-tree -r --name-only -z 486e05ba -- util
scripts .github`, saved to tracked_486e05ba.z). Everything else is the gate's code, unchanged.
Runs: (1) whole scope, as the CI step does; (2) util/ only, named-files mode, as pre-commit would on those files;
(3) the 70 rewritten probes alone, named mode, against an EMPTY baseline (a new file may hold none).
"""
import importlib.util
import json
import sys
from pathlib import Path

BASE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad/lane16PR2A/g5cq")
ROOT = BASE / "scope486"
spec = importlib.util.spec_from_file_location("hplc", BASE / "home_path_literal_check.py")
mod = importlib.util.module_from_spec(spec)
sys.modules["hplc"] = mod
spec.loader.exec_module(mod)

names = [n for n in (BASE / "tracked_486e05ba.z").read_bytes().decode("utf-8", "surrogateescape").split("\0") if n]
scoped = sorted(n for n in names if mod.in_scope(n))
mod.tracked = lambda root: scoped
print(f"tracked in util/scripts/.github: {len(names)}; in scope: {len(scoped)}")
print("=== (1) whole scope, CI form ===")
rc1 = mod.main(["--root", str(ROOT)])
print("exit", rc1)
print("=== (2) util/ only, named-files form ===")
util_files = [str(ROOT / n) for n in scoped if n.startswith("util/")]
rc2 = mod.main(["--root", str(ROOT)] + util_files)
print("exit", rc2)
print("=== (3) the 70 rewritten probes, named form, empty baseline ===")
seventy = [line.split("\t", 1)[1] for line in (BASE / "namestatus.txt").read_text().splitlines() if "2026-10-10_phase12_r" in line]
empty = BASE / "empty_baseline.json"
empty.write_text(json.dumps({"schema": 1, "about": "empty", "files": {}}) + "\n", encoding="utf-8")
rc3 = mod.main(["--root", str(ROOT), "--baseline", str(empty)] + [str(ROOT / n) for n in seventy])
print("exit", rc3)
print("=== (4) the 55 round-1 probes + 4 new tools, named form, empty baseline ===")
added = [line.split("\t", 1)[1] for line in (BASE / "namestatus.txt").read_text().splitlines() if line.startswith("A\t")]
rc4 = mod.main(["--root", str(ROOT), "--baseline", str(empty)] + [str(ROOT / n) for n in added])
print("exit", rc4)
bl = json.loads((ROOT / "conf/home_path_literal_baseline.json").read_text())
listed_70 = [n for n in seventy if n in bl["files"]]
print("of the 70, listed in the baseline:", len(listed_70))
listed_new = [n for n in added if n in bl["files"]]
print("of the 59 added, listed in the baseline:", len(listed_new))
print("baseline: files", len(bl["files"]), "lines", sum(bl["files"].values()))
