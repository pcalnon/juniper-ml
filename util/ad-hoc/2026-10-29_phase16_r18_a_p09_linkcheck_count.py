# Archived 2026-10-29: Phase 16 review, round 18, Lane 16P-R18A (replay and re-derivation of round 17's generated pass, its template's assembly, records, probes and the G5 hand edit) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p09_linkcheck_count.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count the files juniper-check-doc-links would scan in a commit's tree with the hook's excludes and --exclude tmp:
suffix .md/.markdown/.rst/.txt, no path component in the checker's skip set or the excludes, a symlink to another
counted file counted once (CLAUDE.md -> AGENTS.md), a symlink into an excluded directory still counted by its own path.

Usage: python3 p09_linkcheck_count.py <git ls-tree -r output>
"""

import sys
from pathlib import Path

SKIP = {".git", ".claude", "__pycache__", ".pytest_cache", ".mypy_cache", "node_modules", ".egg-info", "htmlcov", ".trunk", ".vscode", ".idea"}
EXCL = {"CHANGELOG.md", "analysis", "development", "fixes", "history", "legacy", "pull_requests", "releases", "templates", "tmp"}
EXT = {".md", ".markdown", ".rst", ".txt"}
rows = []
for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
    meta, path = line.split("\t", 1)
    mode, _typ, blob = meta.split()
    rows.append((mode, blob, path))
kept = []
for mode, blob, path in rows:
    p = Path(path)
    if p.suffix not in EXT:
        continue
    if any(part in SKIP | EXCL for part in p.parts):
        continue
    kept.append((mode, path))
links = [p for m, p in kept if m == "120000"]
print("counted (before symlink dedupe):", len(kept), "symlinks among them:", links)
by_ext = {}
for _m, p in kept:
    by_ext[Path(p).suffix] = by_ext.get(Path(p).suffix, 0) + 1
print("by suffix:", by_ext)
