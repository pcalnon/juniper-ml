#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27B (adversarial on round 26's changes: C6 and O13, the archive record's Round 25 corrections, the gate scripts' hand archive, #2360's fetch before merge-tree, a stopped leg's .sha time, the bar's f008 step, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q10_dpk_markers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27B probe: compare the detect-private-key marker lists of the cached
pre-commit-hooks revs (found by pre-commit's db.db, read-only), by count and by equality,
printing no marker. Also prints which copy `ls .../*/pre_commit_hooks/detect_private_key.py | head -1`
would pick (the glob's sorted first match).
"""
import ast
import glob
import hashlib
import os
import sqlite3
from pathlib import Path


def markers(path):
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.value, (ast.List, ast.Tuple)):
            vals = [e.value for e in node.value.elts if isinstance(e, ast.Constant) and isinstance(e.value, bytes)]
            if vals:
                return vals
    return []


def main():
    db = os.path.expanduser("~/.cache/pre-commit/db.db")
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        rows = con.execute("select ref, path from repos where repo=?", ("https://github.com/pre-commit/pre-commit-hooks",)).fetchall()
    finally:
        con.close()
    lists = {}
    for ref, path in sorted(rows):
        dpk = Path(path) / "pre_commit_hooks" / "detect_private_key.py"
        if not dpk.is_file():
            print(f"{ref}: {path}: no detect_private_key.py")
            continue
        ms = markers(dpk)
        digest = hashlib.sha256(b"\n".join(ms)).hexdigest()[:16]
        lists[ref] = ms
        print(f"{ref}: {Path(path).name}: {len(ms)} markers, list digest {digest}")
    refs = list(lists)
    for a in refs:
        for b in refs:
            if a < b:
                print(f"{a} == {b}: {lists[a] == lists[b]}")
    first = sorted(glob.glob(os.path.expanduser("~/.cache/pre-commit/*/pre_commit_hooks/detect_private_key.py")))
    print("glob sorted first:", Path(first[0]).parent.parent.name if first else None)


if __name__ == "__main__":
    main()
