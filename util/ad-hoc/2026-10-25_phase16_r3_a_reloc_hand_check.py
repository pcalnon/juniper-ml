#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3A (replay and re-derivation of round 2's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'reloc/hand_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Hand reading of the 151 relocation rows, checked against canopy's text.

For each row this script holds my own classification (read from each row's context in the port source):
  PORT, RENDERER, ELSEWHERE (read at another commit or tag), or MERGE with the file the reference truly names.
For each MERGE row it maps the cited range through the TRUE file's hunks in the archived zero-context diff and checks
that the lines at 25c5c887 equal the mapped lines at afed03f0, and that no hunk touches them.

Usage: hand_check.py <relocator.py> <rows.jsonl> <diff> <canopy_dir_with_25c5c887_and_afed03f0>
"""
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

reloc_path, rows_path, diff_path, cdir = sys.argv[1:5]
spec = importlib.util.spec_from_file_location("reloc", reloc_path)
reloc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reloc)

FILES = {
    "dashboard_manager.py": ("src/frontend/dashboard_manager.py", "dashboard_manager.py"),
    "src/frontend/dashboard_manager.py": ("src/frontend/dashboard_manager.py", "dashboard_manager.py"),
    "docs/USER_MANUAL.md": ("docs/USER_MANUAL.md", "USER_MANUAL.md"),
    "CHANGELOG.md": ("CHANGELOG.md", "CHANGELOG.md"),
    "test_poll_gating.py": ("src/tests/unit/frontend/test_poll_gating.py", "test_poll_gating.py"),
    "main.py": ("src/main.py", "main.py"),
    "metrics_panel.py": ("src/frontend/components/metrics_panel.py", "metrics_panel.py"),
    "canopy_constants.py": ("src/canopy_constants.py", "canopy_constants.py"),
    "base_component.py": ("src/frontend/base_component.py", "base_component.py"),
    "demo_mode.py": ("src/demo_mode.py", "demo_mode.py"),
    "src/backend/__init__.py": ("src/backend/__init__.py", "backend__init__.py"),
    "settings.py": ("src/settings.py", "settings.py"),
    "docs/demo/DEMO_MODE_QUICK_START.md": ("docs/demo/DEMO_MODE_QUICK_START.md", "DEMO_MODE_QUICK_START.md"),
}

PORT = {15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 37, 53}
RENDERER = {28, 29, 30, 31, 32, 33, 34, 35, 36, 47, 56, 105, 108, 141, 142}
# read at 4f69524b, at a release tag, or (151) a Phase 10 citation made before canopy#731
ELSEWHERE = {38, 39, 40, 63, 64, 89, 92, 110, 111, 112, 113, 118, 119, 120, 121, 147, 148, 149, 150, 151}
# rows whose true file differs from the relocator's attribution (or which it left NOFILE)
TRUE_FILE = {41: "dashboard_manager.py", 42: "dashboard_manager.py", 59: "docs/USER_MANUAL.md",
             65: "docs/USER_MANUAL.md", 66: "docs/USER_MANUAL.md", 67: "docs/USER_MANUAL.md",
             74: "docs/USER_MANUAL.md", 75: "docs/USER_MANUAL.md", 71: "docs/USER_MANUAL.md"}

hunks = reloc.parse_diff(Path(diff_path).read_text(encoding="utf-8"))
rows = [json.loads(x) for x in Path(rows_path).read_text(encoding="utf-8").splitlines() if x.strip()]
cache = {}


def lines(rev, local):
    key = (rev, local)
    if key not in cache:
        cache[key] = Path(cdir, rev, local).read_text(encoding="utf-8").split("\n")
    return cache[key]


cats = Counter()
problems = []
for i, r in enumerate(rows, 1):
    if i in PORT:
        cats["PORT"] += 1
        assert r["status"] == "PORT", (i, r["status"])
        continue
    if i in RENDERER:
        cats["RENDERER"] += 1
        continue
    if i in ELSEWHERE:
        cats["ELSEWHERE"] += 1
        continue
    fname = TRUE_FILE.get(i, r.get("file"))
    path, local = FILES[fname]
    a, b = r["old"]
    new, touched = reloc.map_range(hunks.get(path, []), a, b)
    if touched:
        problems.append((i, "TOUCHED", fname, a, b))
        continue
    na, nb = new
    old_txt = lines("25c5c887", local)[a - 1:b]
    new_txt = lines("afed03f0", local)[na - 1:nb]
    same = old_txt == new_txt
    kind = "moved" if (na, nb) != (a, b) else "unchanged"
    cats["MERGE-" + kind] += 1
    if not same:
        problems.append((i, "CONTENT DIFFERS", fname, a, b, na, nb))
    if r["status"] in ("MOVED", "UNCHANGED") and i not in TRUE_FILE:
        if r.get("new") != [na, nb]:
            problems.append((i, "relocator new differs from my mapping", r.get("new"), [na, nb]))
    print(f"{i:3d} {fname:<28} {a}-{b} -> {na}-{nb} {kind:<9} content {'same' if same else 'DIFFERS'} | {old_txt[0].strip()[:70] if old_txt else ''}")
print()
print(dict(cats))
print("at the merge:", cats["MERGE-moved"] + cats["MERGE-unchanged"], "moved", cats["MERGE-moved"], "unchanged", cats["MERGE-unchanged"])
print("non-PORT rows:", sum(v for k, v in cats.items() if k != "PORT"))
print("PROBLEMS:", problems if problems else "none")
