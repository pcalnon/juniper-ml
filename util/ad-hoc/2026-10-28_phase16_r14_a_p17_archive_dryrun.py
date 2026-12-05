#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14A (replay and re-derivation of round 13's pass, records, probes, the G5 tool's three new refusals and the archive of round 12's rebuild check) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p17_archive_dryrun.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R14A p17: re-run round 13's lane archive as a DRY RUN, with the excludes probe_archive_runs.md's Round 13
section records and round 13's 24 blob listings, using the archiver from ext/cc2bd0ba (unchanged in round 13, and
whose util/ad-hoc/ lacks the round-13 targets), and compare its output line for line with round 13's
r13_archive_dryrun.txt. --dry-run writes nothing."""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
R13 = HERE.parents[1] / "phase16-round13"
ARCHIVER = HERE / "ext" / "cc2bd0ba" / "util" / "ad-hoc" / "2026-10-24_archive_phase16_lane_probes.py"
EXCLUDES = {
    "a": ["arch30/*", "arch_p12/*", "arch_r1_11/*", "canary/*", "full4d/*", "fullcc2/*", "p16tools/*", "tools/*", "replay/*", "want/*", "canopy_main_*.py", "canopy_security_*.py", "p06_4d.py", "p06_cc2.py", "pass_r12.py"],
    "b": ["canopy/*", "tools/*", "freeze/*", "gh/*", "mt/*", "r12_pass.py"],
}


def main():
    cmd = [sys.executable, "-B", str(ARCHIVER), "--round", "13", "--date", "2026-10-28", "--lane", f"a={R13 / 'lane16PR13A'}=A", "--lane", f"b={R13 / 'lane16PR13B'}=B"]
    for f in sorted((R13 / "blobs").glob("*.txt")):
        cmd += ["--blobs", str(f)]
    for lane, globs in EXCLUDES.items():
        for g in globs:
            cmd += ["--exclude", f"{lane}={g}"]
    cmd.append("--dry-run")
    r = subprocess.run(cmd, capture_output=True, text=True)
    mine = (r.stdout + r.stderr).splitlines()
    theirs = (R13 / "r13_archive_dryrun.txt").read_text(encoding="utf-8").splitlines()
    print("rc", r.returncode, "| mine:", mine[-1] if mine else None, "| recorded:", theirs[-1] if theirs else None)
    print("identical line for line:", mine == theirs, f"({len(mine)} vs {len(theirs)} lines)")
    if mine != theirs:
        a, b = set(mine), set(theirs)
        print("only mine:", sorted(a - b)[:10])
        print("only recorded:", sorted(b - a)[:10])


if __name__ == "__main__":
    main()
