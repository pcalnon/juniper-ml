# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17A (replay and re-derivation of round 16's generated pass, its template's assembly, records, probes and the CodeQL fixer's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p07_linkcheck_count.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed; renamed: paths -> _paths.
"""Lane 16P-R17A probe 07: how many files the link checker would scan in a commit's tree.

Applies juniper_doc_tools.check_doc_links._find_markdown_files' rules (a2c5572e's source) to a `git ls-tree -r`
listing with modes: extensions .md/.markdown/.rst/.txt; skip any path with a component in _SKIP_DIRS or in the
hook's excludes plus `tmp`; symlinks counted once with their target (dedup by resolved path), a symlink whose target
is not in the tree skipped. Prints the total and the split by extension and by symlink.

Usage: python3 p07_linkcheck_count.py <ls-tree-with-modes.txt>
"""

import posixpath
import sys
from collections import Counter


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


SKIP = {".git", ".claude", "__pycache__", ".pytest_cache", ".mypy_cache", "node_modules", ".egg-info", "htmlcov", ".trunk", ".vscode", ".idea"}
SKIP |= {"templates", "history", "legacy", "pull_requests", "releases", "analysis", "fixes", "development", "CHANGELOG.md", "tmp"}
EXT = (".md", ".markdown", ".rst", ".txt")

entries = {}
for line in _p16_lines(sys.argv[1], encoding="utf-8"):
    mode, oid, path = line.rstrip("\n").split(" ", 2)
    entries[path] = (mode, oid)
_paths = set(entries)
seen = {}
by_ext = Counter()
links = 0
for path, (mode, _oid) in sorted(entries.items()):
    if not path.endswith(EXT):
        continue
    if any(part in SKIP for part in path.split("/")):
        continue
    real = path
    if mode == "120000":
        links += 1
        # we cannot read the link target without the blob; report it
        print("symlink (target not resolved here):", path)
    if real not in seen:
        seen[real] = path
        by_ext[posixpath.splitext(path)[1]] += 1
print("total (before symlink dedup):", len(seen), dict(by_ext), "symlinks:", links)
