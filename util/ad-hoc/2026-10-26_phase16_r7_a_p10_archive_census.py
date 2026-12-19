#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 7, Lane 16P-R7A (replay and re-derivation of round 6's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p10_archive_census.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R7A probe: census of round 6's lane .py files against the archiver's rules (dry, writes nothing).

Emulates 2026-10-24_archive_phase16_lane_probes.py at 9c285e55 (rglob *.py, skip __pycache__, excludes first by
fnmatch on the lane-relative path, then copies by blob id in the listings), with round 6's excludes as
probe_archive_runs.md lists them. Then classifies every file independently: archived (its target name is among the
frozen round-6 probes), a copy the listings recognise (blob id), or matched by an exclude; and reports any file that
is none of these, and, for the excluded files, how many the listings recognise by content.

usage: p10_archive_census.py <laneA> <laneB> <blobs_dir> <frozen_dir>
"""

import fnmatch
import hashlib
import sys
from pathlib import Path

EXCLUDES = {
    "a": ["replay/*", "after/*", "before/*", "ext/*", "mylistings/*", "triage/*", "pass_r5.py", "archiver.py", "fixer_78e5fd8f.py", "reachability_tool.py"],
    "b": ["ext/*", "out/*", "sim/*", "r5probes/*"],
}


def blob_id(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def main():
    la, lb, blobs_dir, frozen_dir = (Path(x) for x in sys.argv[1:5])
    known = set()
    for p in sorted(blobs_dir.glob("*.txt")):
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip():
                known.add(line.split(" ", 1)[0])
    frozen = {p.name for p in frozen_dir.glob("2026-10-26_phase16_r6_*.py")}
    archive, copies, excluded = [], [], []
    none_of_these = []
    excl_recognised = 0
    excl_unrecognised = []
    total = 0
    for name, root in (("a", la), ("b", lb)):
        for f in sorted(root.rglob("*.py")):
            if "__pycache__" in f.parts:
                continue
            total += 1
            data = f.read_bytes()
            rel = f.relative_to(root).as_posix()
            bid = blob_id(data)
            is_excl = any(fnmatch.fnmatch(rel, g) for g in EXCLUDES[name])
            is_copy = bid in known
            target = f"2026-10-26_phase16_r6_{name}_{rel.replace('/', '_')}"
            is_arch = target in frozen
            # the archiver's own order
            if is_excl:
                excluded.append((name, rel))
                if is_copy:
                    excl_recognised += 1
                else:
                    excl_unrecognised.append((name, rel))
            elif is_copy:
                copies.append((name, rel))
            else:
                archive.append((name, rel, is_arch))
            if not (is_arch or is_copy or is_excl):
                none_of_these.append((name, rel))
    print(f"lane .py files: {total}")
    print(f"TOTAL archive={len(archive)} left-out-copies={len(copies)} excluded={len(excluded)} (archiver's order)")
    print(f"archive candidates whose target is a frozen round-6 probe: {sum(1 for a in archive if a[2])} of {len(archive)}; frozen round-6 probes: {len(frozen)}")
    print(f"excluded files the listings recognise by content: {excl_recognised} of {len(excluded)}")
    for name, rel in excl_unrecognised[:40]:
        print(f"  EXCLUDED, NOT A RECOGNISED COPY  {name}: {rel}")
    if len(excl_unrecognised) > 40:
        print(f"  ... {len(excl_unrecognised) - 40} more")
    print(f"files that are none of archived / recognised copy / excluded: {len(none_of_these)}")
    for name, rel in none_of_these:
        print(f"  NONE  {name}: {rel}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
