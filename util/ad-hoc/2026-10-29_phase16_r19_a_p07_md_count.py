# Archived 2026-10-29: Phase 16 review, round 19, Lane 16P-R19A (replay and re-derivation of round 18's generated pass, its template's assembly, records, probes and its two hand edits) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p07_md_count.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 19, lane A, probe 07: count a tree listing's markdown files under the link check's excludes.

The checker skips any path component equal to an excluded name. Prints the count of `*.md` files left, and the
archived-probe counts of util/ad-hoc/ (2026-10-10 'phase12' probes and Phase 16 'phase16_rN_' probes).

Usage: python3 p07_md_count.py <ls-tree listing> [<second listing>]
"""

import re
import sys
from pathlib import Path

EXCL = {"CHANGELOG.md", "analysis", "development", "fixes", "history", "legacy", "pull_requests", "releases", "templates", "tmp"}
SKIP = {".git", ".claude", "__pycache__", ".pytest_cache", ".mypy_cache", "node_modules", ".egg-info", "htmlcov", ".trunk", ".vscode", ".idea"}
for arg in sys.argv[1:]:
    paths = Path(arg).read_text(encoding="utf-8").splitlines()
    md = [p for p in paths if p.endswith(".md") and not (set(p.split("/")) & EXCL)]
    print(f"{arg}: {len(paths)} paths, {len(md)} markdown files under the excludes")
    docs = [p for p in paths if p.endswith((".md", ".markdown", ".rst", ".txt")) and not (set(p.split("/")) & (EXCL | SKIP))]
    print(f"  the checker's extensions (.md .markdown .rst .txt) under the excludes and its skip dirs: {len(docs)}")
    adhoc = [p for p in paths if p.startswith("util/ad-hoc/") and p.count("/") == 2 and p.endswith(".py")]
    p12 = [p for p in adhoc if re.match(r"util/ad-hoc/2026-10-10_phase12_r\d+_[ab]_", p)]
    p16 = [p for p in adhoc if re.match(r"util/ad-hoc/2026-10-\d\d_phase16_r\d+_[abo]_", p)]
    p16ab = [p for p in p16 if re.match(r"util/ad-hoc/2026-10-\d\d_phase16_r\d+_[ab]_", p)]
    p16o = [p for p in p16 if re.match(r"util/ad-hoc/2026-10-\d\d_phase16_r\d+_o_", p)]
    print(f"  util/ad-hoc .py: {len(adhoc)}; 2026-10-10 lane probes (phase12_rN_[ab]): {len(p12)}; Phase 16 phase16_rN_[abo]: {len(p16)} ([ab] {len(p16ab)}, o {len(p16o)})")
