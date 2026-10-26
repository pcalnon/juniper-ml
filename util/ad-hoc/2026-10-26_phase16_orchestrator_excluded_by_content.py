#!/usr/bin/env python
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-26
# Status      : ad-hoc — Phase 16's orchestrator gate helper; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
"""Classify each file a Phase 16 probe-archive dry run EXCLUDED by glob: a copy the blob listings recognise, or a file
they do not (a lane's extraction or reconstruction). Read-only.

Each round's record in ``reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`` gives this split as its
"By content" line. Round 6 ran it from the orchestrator's tmpfs scratchpad with its paths written in; round 7 moved it
here with its paths as arguments (Lane 16P-R7B's MINOR 5).

    python3 util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py --dryrun <archiver dry-run output> \\
        --blobs-dir <directory of git ls-tree listings> --lane a=<lane directory> --lane b=<lane directory>
"""
import argparse
import hashlib
import re
import sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dryrun", required=True)
    ap.add_argument("--blobs-dir", required=True)
    ap.add_argument("--lane", action="append", required=True, help="NAME=DIR")
    args = ap.parse_args()
    lanes = dict(spec.split("=", 1) for spec in args.lane)
    ids = set()
    for f in sorted(Path(args.blobs_dir).glob("*.txt")):
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                ids.add(line.split(" ", 1)[0])
    known, unknown = 0, []
    for line in Path(args.dryrun).read_text(encoding="utf-8").splitlines():
        m = re.match(r"^EXCLUDED\s+(\w+): (.+)$", line)
        if not m:
            continue
        data = (Path(lanes[m.group(1)]) / m.group(2)).read_bytes()
        # A git blob id, not a security use of SHA-1.
        if hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest() in ids:
            known += 1
        else:
            unknown.append(f"{m.group(1)}: {m.group(2)}")
    print("recognised copies:", known)
    print("not recognised:", len(unknown))
    for u in unknown:
        print("  ", u)
    return 0


if __name__ == "__main__":
    sys.exit(main())
