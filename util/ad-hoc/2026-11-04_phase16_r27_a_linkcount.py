# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27A (replay and re-derivation of round 26's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o, its two hand-archived gate scripts and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'linkcount.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27A: count the doc files juniper-check-doc-links would scan in a tree listing: its _DOC_EXTENSIONS
(.md, .markdown, .rst, .txt), skipping any path component in its _SKIP_DIRS or the gate's excludes, less symlinks
(mode 120000), which it dedupes by real path.
Usage: python3 linkcount.py <ls-tree listing with '%(objectmode) %(path)'>
"""
import sys
from collections import Counter
from pathlib import Path

EXT = (".md", ".markdown", ".rst", ".txt")
SKIP = {".git", ".claude", "__pycache__", ".pytest_cache", ".mypy_cache", "node_modules", ".egg-info", "htmlcov", ".trunk", ".vscode", ".idea"}
EXCL = {"templates", "history", "legacy", "pull_requests", "releases", "analysis", "fixes", "development", "CHANGELOG.md", "tmp"}
n = links = 0
by_ext = Counter()
for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
    mode, path = line.split(" ", 1)
    if not path.endswith(EXT):
        continue
    if any(part in SKIP | EXCL for part in path.split("/")):
        continue
    n += 1
    by_ext[Path(path).suffix] += 1
    if mode == "120000":
        links += 1
        print(f"symlink: {path}")
print(f"doc files outside the skips: {n} {dict(by_ext)}; symlinks among them: {links}; less symlinks: {n - links}")
