# Archived 2026-10-30: Phase 16 review, round 20, Lane 16P-R20A (replay and re-derivation of round 19's generated pass, its template's assembly, its wrapped texts, records, probes and its archive redo) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p08_linkcheck_count.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R20A probe p08: the doc-link checker's file count, from a commit's ``git ls-tree -r`` listing.

Mirrors ``juniper_doc_tools.check_doc_links._find_markdown_files`` at bc31fc3c: suffixes .md/.markdown/.rst/.txt; skip any
path with a component in the built-in skip set or the hook's excludes plus ``tmp``; skip a broken symlink; dedupe by
resolved path (a symlink to a file already counted is counted once). Symlink targets come from a ``git cat-file
--batch`` output for the listing's 120000 blobs.

Usage: python3 p08_linkcheck_count.py <ls-tree -r output> <cat-file --batch output>
"""

import posixpath
import sys
from pathlib import Path

SKIP = {".git", ".claude", "__pycache__", ".pytest_cache", ".mypy_cache", "node_modules", ".egg-info", "htmlcov", ".trunk", ".vscode", ".idea"}
EXCL = {"templates", "history", "legacy", "pull_requests", "releases", "analysis", "fixes", "development", "CHANGELOG.md", "tmp"}
EXT = {".md", ".markdown", ".rst", ".txt"}
entries = {}
for ln in Path(sys.argv[1]).read_text(encoding="utf-8").split("\n"):
    if not ln:
        continue
    meta, path = ln.split("\t", 1)
    mode, _typ, sha = meta.split()
    entries[path] = (mode, sha)
# parse cat-file --batch: "<sha> blob <size>\n<content>\n"
targets = {}
raw = Path(sys.argv[2]).read_bytes()
i = 0
while i < len(raw):
    nl = raw.index(b"\n", i)
    sha, _t, size = raw[i:nl].decode().split()
    content = raw[nl + 1:nl + 1 + int(size)].decode()
    targets[sha] = content
    i = nl + 1 + int(size) + 1
files = {p for p, (m, s) in entries.items() if m != "120000"}


def resolve(p, depth=0):
    m, s = entries.get(p, (None, None))
    if m == "120000" and depth < 10:
        t = posixpath.normpath(posixpath.join(posixpath.dirname(p), targets[s]))
        return resolve(t, depth + 1)
    return p


seen, counted, broken, dup = set(), 0, 0, 0
for p in sorted(entries):
    if posixpath.splitext(p)[1] not in EXT:
        continue
    if any(part in SKIP or part in EXCL for part in p.split("/")):
        continue
    real = resolve(p)
    if real not in files:
        broken += 1
        continue
    if real in seen:
        dup += 1
        continue
    seen.add(real)
    counted += 1
print(f"counted {counted}; symlink duplicates {dup}; broken or out-of-tree symlinks {broken}")
