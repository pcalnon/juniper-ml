#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8A (replay and re-derivation of round 7's pass, records, probes and gate helpers) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p07_archive_dryrun.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R8A probe 07: re-run round 7's probe archive as a DRY RUN, read-only on round 7's scratch.

Runs this lane's scratch copy of the archiver (extracted from 33d3605e, so its targets resolve under this lane's
scratch and no "target exists" refusal can fire), with round 7's lanes, every blob listing (18) and the excludes
`probe_archive_runs.md` records for round 7, plus `--dry-run`. Writes its output ONLY to this lane's scratch.
"""

import subprocess  # nosec B404 - runs a scratch copy of a repository script
import sys
from pathlib import Path

ME = Path(__file__).resolve().parent
R7 = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/1bb096b9-4c2f-4b8b-b51c-06c3dad5e03f/scratchpad")
ARCHIVER = ME / "ext_33d" / "2026-10-24_archive_phase16_lane_probes.py"
LABEL_A = "Lane 16P-R7A (replay and re-derivation of round 6's pass, records and probes)"
LABEL_B = "Lane 16P-R7B (adversarial on round 6's changes: the reaper rule, the trio, the holders and the landing)"
EXCL_A = ["replay/*", "before/*", "after/*", "ext/*", "frozen_probes/*", "rebuild_prefix/*", "triage/*", "pass_r6.py"]
EXCL_B = ["out/*", "mdlint/*", "gl/*"]


def main():
    cmd = [sys.executable, "-I", str(ARCHIVER), "--round", "7", "--date", "2026-10-26",
           "--lane", f"a={R7 / 'lane16PR7A'}={LABEL_A}", "--lane", f"b={R7 / 'lane16PR7B'}={LABEL_B}"]
    listings = sorted((R7 / "blobs").glob("*.txt"))
    for f in listings:
        cmd += ["--blobs", str(f)]
    for g in EXCL_A:
        cmd += ["--exclude", f"a={g}"]
    for g in EXCL_B:
        cmd += ["--exclude", f"b={g}"]
    cmd.append("--dry-run")
    r = subprocess.run(cmd, capture_output=True, text=True, check=False)  # nosec B603 - fixed argv, no shell
    out = ME / "r7_archive_dryrun_rerun.txt"
    out.write_text(r.stdout + r.stderr, encoding="utf-8")
    print("listings", len(listings), "exit", r.returncode, "output", out)
    for line in (r.stdout + r.stderr).splitlines():
        if line.startswith(("TOTAL", "REFUSED", "ARCHIVE", "COPY")):
            print(line)


if __name__ == "__main__":
    sys.exit(main())
