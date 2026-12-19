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
"""Run one round's Phase 16 lane-probe archive: pass every blob listing in ``<scratch>/blobs/`` and each lane's
excludes, and keep the archiver's full output in ``<scratch>/r<round>_archive_{dryrun,run}.txt``. A dry run unless
``--real``. A wrapper only: the archiver is ``util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py``.

Rounds 5 to 7 each wrote a copy of this in the orchestrator's tmpfs scratchpad with its paths written in; round 7
moved it here with its paths as arguments (Lane 16P-R7B's MINOR 5). Run it from the juniper-ml worktree root:

    python3 util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py --scratch <dir> --round 7 \\
        --date 2026-10-26 --lane "a=lane16PR7A=<label>" --lane "b=lane16PR7B=<label>" \\
        --exclude "a=ext/*" [--exclude ...] [--real]
"""
import argparse
import subprocess  # nosec B404 - runs the archiver, a repository script
import sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scratch", required=True, help="the orchestrator's scratch directory, holding blobs/ and the lanes")
    ap.add_argument("--round", required=True)
    ap.add_argument("--date", required=True)
    ap.add_argument("--lane", action="append", required=True, help="NAME=SUBDIR=LABEL, SUBDIR under --scratch")
    ap.add_argument("--exclude", action="append", default=[], help="NAME=GLOB, relative to that lane's directory")
    ap.add_argument("--real", action="store_true")
    args = ap.parse_args()
    s = Path(args.scratch)
    cmd = [sys.executable, "util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py", "--round", args.round, "--date", args.date]
    for spec in args.lane:
        name, sub, label = spec.split("=", 2)
        cmd += ["--lane", f"{name}={s / sub}={label}"]
    listings = sorted((s / "blobs").glob("*.txt"))
    for f in listings:
        cmd += ["--blobs", str(f)]
    for spec in args.exclude:
        cmd += ["--exclude", spec]
    if not args.real:
        cmd.append("--dry-run")
    r = subprocess.run(cmd, capture_output=True, text=True)  # nosec B603 - fixed argv, no shell
    out = s / f"r{args.round}_archive_{'run' if args.real else 'dryrun'}.txt"
    out.write_text(r.stdout + r.stderr, encoding="utf-8")
    print("listings", len(listings), "exit", r.returncode, "output", out)
    print("\n".join(line for line in (r.stdout + r.stderr).splitlines() if not line.startswith("EXCLUDED")))
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
