#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8A (replay and re-derivation of round 7's pass, records, probes and gate helpers) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p08_r7_lane_census.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: meta -> _meta.
"""Lane 16P-R8A probe 08: census of round 7's two lane directories, independent of the archiver's enumeration.

For every file (os.walk, symlinks reported, not followed): extension counts per lane; and for every `.py` file, its
class under round 7's record: ARCHIVED (an archived probe in 33d3605e's util/ad-hoc equals header + this file, or this
file after the fixer), COPY (its blob id is in a listing), EXCLUDED (matches a recorded exclude glob), or NONE.
Read-only on round 7's scratch.

usage: p08_r7_lane_census.py <ls-tree 33d3605e listing>
"""

import fnmatch
import hashlib
import os
import sys
from collections import Counter
from pathlib import Path

R7 = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/1bb096b9-4c2f-4b8b-b51c-06c3dad5e03f/scratchpad")
LANES = {"a": R7 / "lane16PR7A", "b": R7 / "lane16PR7B"}
EXCL = {"a": ["replay/*", "before/*", "after/*", "ext/*", "frozen_probes/*", "rebuild_prefix/*", "triage/*", "pass_r6.py"],
        "b": ["out/*", "mdlint/*", "gl/*"]}


def blob_id(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def main():
    listing_ids = set()
    for f in sorted((R7 / "blobs").glob("*.txt")):
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                listing_ids.add(line.split(" ", 1)[0])
    archived = set()
    with open(sys.argv[1], encoding="utf-8") as fh:
        for line in fh:
            _meta, name = line.rstrip("\n").split("\t", 1)
            if name.startswith("util/ad-hoc/2026-10-26_phase16_r7_"):
                archived.add(name.split("/")[-1])
    print(f"archived r7 probes in 33d3605e: {len(archived)}")
    for lane, root in LANES.items():
        exts, tops, symlinks = Counter(), Counter(), 0
        classes = Counter()
        none = []
        for dirpath, dirnames, filenames in os.walk(root):
            for dn in list(dirnames):
                if (Path(dirpath) / dn).is_symlink():
                    symlinks += 1
            for fn in filenames:
                fp = Path(dirpath) / fn
                rel = fp.relative_to(root).as_posix()
                if fp.is_symlink():
                    symlinks += 1
                exts[fp.suffix or "(none)"] += 1
                tops[rel.split("/")[0] if "/" in rel else "(root)"] += 1
                if fp.suffix != ".py" or "__pycache__" in fp.parts:
                    continue
                target = f"2026-10-26_phase16_r7_{lane}_{rel.replace('/', '_')}"
                if any(fnmatch.fnmatch(rel, g) for g in EXCL[lane]):
                    classes["EXCLUDED"] += 1
                elif blob_id(fp.read_bytes()) in listing_ids:
                    classes["COPY"] += 1
                elif target in archived:
                    classes["ARCHIVED"] += 1
                else:
                    classes["NONE"] += 1
                    none.append(rel)
        print(f"lane {lane}: files={sum(exts.values())} symlinks={symlinks}")
        print(f"   by extension: {dict(sorted(exts.items()))}")
        print(f"   by top level: {dict(sorted(tops.items()))}")
        print(f"   .py classes: {dict(classes)} total_py={sum(classes.values())}")
        for r in none:
            print(f"   NONE: {r}")


if __name__ == "__main__":
    sys.exit(main())
