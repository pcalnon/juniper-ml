#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p_gtmp_ids.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34B probe: from a `git ls-tree -r <tree>` listing, write the blob ids of gate G-TMP's in-scope files.

Usage: p_gtmp_ids.py <ls-tree listing> <ids out> <checker.py>

The checker's own `in_scope` decides the scope (imported from the copy of main's checker given as the
third argument). A symlink (mode 120000) is skipped, as the checker's `readable` skips it. The ids go
one per line, for `git cat-file --batch < ids`.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path


def load(path: str):
    spec = importlib.util.spec_from_file_location("gtmp_checker", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["gtmp_checker"] = mod
    spec.loader.exec_module(mod)
    return mod


def rows(listing: str):
    for line in Path(listing).read_text(encoding="utf-8", errors="surrogateescape").splitlines():
        meta, _, rel = line.partition("\t")
        mode, kind, sha = meta.split()[:3]
        yield mode, kind, sha, rel


def main() -> int:
    listing, out, checker = sys.argv[1:4]
    mod = load(checker)
    ids = []
    seen = set()
    n = 0
    for mode, kind, sha, rel in rows(listing):
        if kind != "blob" or mode == "120000" or not mod.in_scope(rel):
            continue
        n += 1
        if sha not in seen:
            seen.add(sha)
            ids.append(sha)
    Path(out).write_text("".join(i + "\n" for i in ids), encoding="ascii")
    print(f"{listing}: {n} in-scope regular files, {len(ids)} distinct blobs -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
