#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkC/blobs_table.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A fork C: tabulate the blobs that plain `git ls-tree <commit> -- <paths>` commands wrote to
blobs_<commit>.txt (seven paths) and blobs3_<commit>.txt (the three scripts) in this directory."""
from pathlib import Path

here = Path(__file__).parent
short = {
    "util/tmp_path_literal_check.py": "checker",
    "conf/tmp_path_literal_baseline.json": "baseline",
    "AGENTS.md": "AGENTS.md",
    ".github/workflows/ci.yml": "ci.yml",
    "util/isolated_stack.bash": "stack",
    "util/reap_pytest_orphans.bash": "reaper",
    "util/ad-hoc/2026-09-04_canopy_verify_instance.bash": "leg",
}
for f in sorted(here.glob("blobs*_*.txt")):
    commit = f.stem.split("_", 1)[1]
    cells = {}
    for line in f.read_text().split("\n"):
        if not line:
            continue
        meta, path = line.split("\t", 1)
        cells[short.get(path, path)] = meta.split()[2][:8]
    order = [v for v in short.values() if v in cells]
    print(f"{f.stem.split('_')[0]:7s}{commit}: " + "  ".join(f"{k}={cells[k]}" for k in order) + ("" if cells else "(no entry: path absent or commit unknown)"))
