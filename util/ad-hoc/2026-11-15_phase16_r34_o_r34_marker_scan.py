# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_marker_scan.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Scan a path list for pre-commit-hooks' ``detect-private-key`` markers, read at run time by AST from the cached hook
so that this file holds none, for the files that hook never sees: the configuration's top-level ``exclude`` drops
``prompts/`` and ``reports/`` before any hook runs (``.pre-commit-config.yaml:41-62``; Lane 16P-R22A's MINOR 1).
Prints the marker count and, per file, only how many markers it holds whole. Usage, from the juniper-ml worktree root:
    python3 tmp/phase16-round34/o/r34_marker_scan.py <cached detect_private_key.py> <path list file>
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
