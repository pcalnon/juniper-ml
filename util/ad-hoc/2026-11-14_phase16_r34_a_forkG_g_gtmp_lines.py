#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkG/g_gtmp_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A, fork G: apply main's G-TMP PATTERN and PRAGMA (read from the lane's copy of main's checker at
187e3258, by ast, without running it) to round 33's 181 archived probes at a tree, and print each literal line.

usage: g_gtmp_lines.py <main's checker copy> <ref root> [<ref root> ...]
A printed line has the owner's home directory, if any, replaced by <home>.
"""
import ast
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_text(encoding="utf-8")
vals = {}
for node in ast.parse(src).body:
    if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id in ("PATTERN", "PRAGMA"):
        if node.targets[0].id == "PATTERN":
            # PATTERN = re.compile(r"...")
            vals["PATTERN"] = re.compile(ast.literal_eval(node.value.args[0]))
        else:
            vals["PRAGMA"] = ast.literal_eval(node.value)
print("PATTERN:", vals["PATTERN"].pattern, "| PRAGMA:", vals["PRAGMA"])
home = "/home/" + "pcalnon"
for root in sys.argv[2:]:
    files = sorted(Path(root, "util", "ad-hoc").glob("2026-11-09_phase16_r33_*"))
    total = 0
    hit_files = 0
    for f in files:
        lines = f.read_text(encoding="utf-8", errors="replace").split("\n")
        hits = [(i + 1, ln) for i, ln in enumerate(lines) if vals["PATTERN"].search(ln) and vals["PRAGMA"] not in ln]
        if hits:
            hit_files += 1
            total += len(hits)
            for n, ln in hits:
                m = vals["PATTERN"].search(ln)
                print(f"  {f.name}:{n}: match {m.group(0)!r} at col {m.start()} after {ln[max(0, m.start() - 12):m.start()]!r} | {ln.replace(home, '<home>')[:150]}")
    print(f"{root}: {len(files)} round-33 files (.py and .bash), {total} literal line(s) in {hit_files} file(s)")
