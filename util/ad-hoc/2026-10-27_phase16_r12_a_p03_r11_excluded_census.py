#!/usr/bin/env python3
# Archived 2026-10-27: Phase 16 review, round 12, Lane 16P-R12A (replay and re-derivation of round 11's pass, records, probes and archived orchestrator scripts) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p03_r11_excluded_census.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R12A probe p03: re-derive round 11's archive census (21 / 0 / 3,164 of 3,185, and 3,155 / 9).

Walks round 11's two lane directories read-only as the archiver does (``rglob('*.py')``, skipping ``__pycache__``),
applies the record's exclude globs (probe_archive_runs.md, round 11), and checks every excluded file's git blob id
against the 22 blob listings in ``tmp/phase16-round11/blobs/`` (round 10's set plus juniper-ml 6a098df8). Prints counts
and the paths of the unrecognised files only.

Usage: python3 p03_r11_excluded_census.py <tmp/phase16-round11 dir>
"""

import fnmatch
import hashlib
import sys
from pathlib import Path

EXCLUDES = {
    "a": ["replay/*", "want/*", "mut/*", "mutA/*", "mutB/*", "mutC/*", "tars/*", "full6a/*", "arch_p16/*", "rebuild_r10/*", "tools/*", "dl2360/*",
          "pass_r10.py", "triage_6a.py", "precommit_helper_6a.py", "check_doc_links_6a.py", "doc_tools_cli_6a.py", "restart_leg_preserving_env_6a.py",
          "g5_rewrite_6a.py", "archiver_6a.py", "fixer_6a.py", "prescreen_6a.py"],
    "b": ["f/*", "dl2360/*"],
}
LANES = {"a": "lane16PR11A", "b": "lane16PR11B"}


def blob_id(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def main():
    base = Path(sys.argv[1])
    known = set()
    listings = sorted((base / "blobs").glob("*.txt"))
    for p in listings:
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip():
                known.add(line.split(" ", 1)[0])
    print(f"listings: {len(listings)}; distinct blob ids: {len(known)}")
    tot = {"archive": 0, "copies": 0, "excluded": 0, "files": 0}
    rec, unrec = 0, []
    per = {}
    for name, d in LANES.items():
        root = base / d
        for f in sorted(root.rglob("*.py")):
            if "__pycache__" in f.parts:
                continue
            tot["files"] += 1
            rel = f.relative_to(root).as_posix()
            data = f.read_bytes()
            if any(fnmatch.fnmatch(rel, g) for g in EXCLUDES[name]):
                tot["excluded"] += 1
                if blob_id(data) in known:
                    rec += 1
                else:
                    unrec.append(f"{name}: {rel}")
                continue
            if blob_id(data) in known:
                tot["copies"] += 1
                continue
            tot["archive"] += 1
            per[name] = per.get(name, 0) + 1
    print(f"walk: {tot}; archive per lane: {per}")
    print(f"excluded recognised: {rec}; not recognised: {len(unrec)}")
    for u in unrec:
        print("   ", u)
    return 0


if __name__ == "__main__":
    sys.exit(main())
