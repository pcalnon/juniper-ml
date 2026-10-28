#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14B (adversarial on round 13's changes: the G-TMP step's signed path through a DIRTY #2360, the log copies, the trio's run directory per command and 8211, canopy#776) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p03_gtmp_ids.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R14B probe p03: list the blob ids of G-TMP's in-scope files in a tree listing.

Usage: p03_gtmp_ids.py <ls-tree listing (mode sha path)> <out ids file>
Scope as #2360's checker at ``96c54b9f`` defines it (``SCOPE_DIRS``, ``SCOPE_SUFFIXES``, ``in_scope``),
read from the extracted copy ``tools/tmp_path_literal_check_96c5.py`` by ``ast`` (never executed here).
Symlinks (mode 120000) are skipped, as ``git ls-files`` + a read would follow them; none is expected.
"""

import ast
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def scope():
    tree = ast.parse((HERE / "tools" / "tmp_path_literal_check_96c5.py").read_text(encoding="utf-8"))
    vals = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            if node.targets[0].id in ("SCOPE_DIRS", "SCOPE_SUFFIXES"):
                vals[node.targets[0].id] = ast.literal_eval(node.value)
    return vals["SCOPE_DIRS"], vals["SCOPE_SUFFIXES"]


def main():
    dirs, sufs = scope()
    listing, out = sys.argv[1], sys.argv[2]
    rows = []
    links = 0
    for line in Path(listing).read_text(encoding="utf-8").splitlines():
        mode, sha, path = line.split(" ", 2)
        parts = path.split("/")
        if len(parts) > 1 and parts[0] in dirs and path.endswith(sufs):
            if mode == "120000":
                links += 1
                continue
            rows.append((sha, path))
    Path(out).write_text("".join(f"{s}\n" for s, _ in rows), encoding="utf-8")
    Path(out + ".paths").write_text("".join(f"{s} {p}\n" for s, p in rows), encoding="utf-8")
    print(f"{len(rows)} in-scope blobs, {links} symlinks skipped; dirs={dirs}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
