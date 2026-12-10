# Archived 2026-10-28: Phase 16 review, round 14, The orchestrator of round 14 (its reads: the round-13 pass's substitutions by section, the excluded files no listing recognises by blob id, the CodeQL fixer's edits, G5 and G-TMP on named files, and the util/ad-hoc census of the E2E run directory's defaults) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r14_g5_gtmp_on_files.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run gate G5 (this branch's checker) and gate G-TMP (#2360's checker at its head, with that head's baseline) on the
files named by glob patterns relative to the repository root, and print each checker's output and exit code.

Usage: python3 r14_g5_gtmp_on_files.py <glob> [<glob> ...]
"""

import subprocess  # nosec B404 - runs repository checkers with fixed argv
import sys
from pathlib import Path

GTMP = "tmp/phase16-round12/orch/tmp_path_literal_check_96c54b9f.py"
GTMP_BASELINE = "tmp/phase16-round13/orch/tmp_path_literal_baseline_96c54b9f.json"


def main():
    files = sorted({str(p) for g in sys.argv[1:] for p in Path(".").glob(g)})
    print(f"{len(files)} file(s)")
    for name, cmd in (
        ("G5", [sys.executable, "-B", "util/home_path_literal_check.py", *files]),
        # The checker's default root is its own file's grandparent, which for this copy is tmp/phase16-round12.
        ("G-TMP", [sys.executable, "-B", GTMP, "--root", str(Path.cwd()), "--baseline", GTMP_BASELINE, *files]),
    ):
        r = subprocess.run(cmd, capture_output=True, text=True)  # nosec B603 - fixed argv, no shell
        out = (r.stdout + r.stderr).strip().splitlines()
        print(f"== {name}: exit {r.returncode}, {len(out)} output line(s)")
        for line in out[:40]:
            print("   " + line[:200])


if __name__ == "__main__":
    main()
