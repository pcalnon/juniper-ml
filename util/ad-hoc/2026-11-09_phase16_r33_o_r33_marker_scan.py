# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_marker_scan.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Scan a path list for pre-commit-hooks' ``detect-private-key`` markers, read at run time by AST from the cached hook
so that this file holds none, for the files that hook never sees: the configuration's top-level ``exclude`` drops
``prompts/`` and ``reports/`` before any hook runs (``.pre-commit-config.yaml:41-62``; Lane 16P-R22A's MINOR 1).
Prints the marker count and, per file, only how many markers it holds whole. Usage, from the juniper-ml worktree root:
    python3 tmp/phase16-round33/o/r33_marker_scan.py <cached detect_private_key.py> <path list file>
"""

import ast
import sys
from pathlib import Path


def markers(hook):
    tree = ast.parse(Path(hook).read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.value, (ast.List, ast.Tuple)):
            vals = [e.value for e in node.value.elts if isinstance(e, ast.Constant) and isinstance(e.value, bytes)]
            if vals:
                return vals
    raise SystemExit("no byte-string list found in the hook")


def main():
    ms = markers(sys.argv[1])
    paths = Path(sys.argv[2]).read_text(encoding="utf-8").split()
    hits = 0
    for p in paths:
        n = sum(1 for m in ms if m in Path(p).read_bytes())
        if n:
            hits += 1
            print(f"HIT {p}: {n} marker(s)")
    print(f"{len(ms)} markers; {len(paths)} files scanned; {hits} with a whole marker")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
