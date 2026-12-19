#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3A (replay and re-derivation of round 2's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'g5/run_gate.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run util/home_path_literal_check.py over a materialised freeze tree, naming every tracked in-scope file.

The gate's whole-scope mode needs `git ls-files`; the named-files mode does not. Naming every tracked in-scope file
(from a `git ls-tree -r --name-only` listing) is the same check, minus NOTEs for baseline entries of absent files.

Usage: run_gate.py <tree_root> <ls_tree_listing> [--plant]
--plant adds a literal line to one archived probe in a copy, to show the gate is not vacuous.
"""
import shutil
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1])
listing = Path(sys.argv[2]).read_text().splitlines()
plant = "--plant" in sys.argv
gate = root / "util" / "home_path_literal_check.py"
spec = __import__("importlib.util").util.spec_from_file_location("g", gate)
g = __import__("importlib.util").util.module_from_spec(spec)
spec.loader.exec_module(g)
rels = [r for r in listing if g.in_scope(r)]
print("in-scope tracked files:", len(rels))
if plant:
    target = root / "util/ad-hoc/2026-10-10_phase12_r8_a_pair_r7.py"
    backup = target.with_suffix(".bak_plant")
    shutil.copy2(target, backup)
    with target.open("a", encoding="utf-8") as fh:
        fh.write('PLANTED = "' + "/home/" + "pcalnon" + '/x"\n')
try:
    r = subprocess.run([sys.executable, "-I", "-B", str(gate), "--root", str(root), *[str(root / x) for x in rels]], capture_output=True, text=True, check=False)
    out = r.stdout.splitlines()
    for line in out:
        if line.startswith(("FAIL", "summary", "fix")) or "PLANTED" in line:
            print(line)
    notes = [x for x in out if x.startswith("NOTE")]
    print("NOTE lines:", len(notes))
    for n in notes[:10]:
        print(n)
    print("exit", r.returncode, r.stderr.strip()[:300])
finally:
    if plant:
        shutil.move(backup, target)
