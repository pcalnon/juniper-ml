# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'linkscope.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R36A probe: re-derive juniper-check-doc-links' file count for a tree, from `git ls-tree -r` output.

Usage: python3 -B linkscope.py <ls-tree -r output> [<extra path list>]
Counts tracked files with a documentation suffix (.md, .markdown, .rst, .txt) none of whose path components is in
the checker's skip set (its built-in _SKIP_DIRS plus the gate's --exclude names), deduping a tracked symlink whose
target resolves to another counted file, as the checker dedupes by real path. An optional list of extra paths (files
on disk that are not tracked) is added under the same rule. Prints the count by suffix and the symlinks. Writes
nothing; reads no working-tree file.
"""

import posixpath
import sys
from pathlib import Path

SKIP = {".git", ".claude", "__pycache__", ".pytest_cache", ".mypy_cache", "node_modules", ".egg-info", "htmlcov", ".trunk", ".vscode", ".idea"}
EXCLUDE = {"templates", "history", "legacy", "pull_requests", "releases", "analysis", "fixes", "development", "CHANGELOG.md", "tmp"}
EXTS = (".md", ".markdown", ".rst", ".txt")


def in_scope(path):
    return path.endswith(EXTS) and not (set(path.split("/")) & (SKIP | EXCLUDE))


def main():
    rows = []
    for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
        meta, path = line.split("\t", 1)
        rows.append((meta.split()[0], path))
    files = {p for m, p in rows if m != "120000" and in_scope(p)}
    links = [(m, p) for m, p in rows if m == "120000" and in_scope(p)]
    by_ext = {}
    for p in files:
        e = posixpath.splitext(p)[1]
        by_ext[e] = by_ext.get(e, 0) + 1
    print(f"tracked regular files in scope: {len(files)} {by_ext}")
    print(f"tracked symlinks in scope: {[p for _m, p in links]}")
    extra = []
    if len(sys.argv) > 2:
        extra = [ln.strip() for ln in Path(sys.argv[2]).read_text(encoding="utf-8").splitlines() if ln.strip()]
        extra = [p for p in extra if in_scope(p) and p not in files]
        print(f"extra files in scope: {len(extra)}")
        for p in extra:
            print(f"   {p}")
    print(f"count (symlinks resolved separately): {len(files) + len(extra)} + symlinks not deduped")


if __name__ == "__main__":
    main()
