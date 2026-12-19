#!/usr/bin/env python
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15A (replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-o re-archive) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p14_prescreen_branch_py.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15A probe p14: run the CodeQL prescreen (ext216/util/ad-hoc/2026-10-05_codeql_python_prescreen.py, as
frozen at 216b4985) over every .py path of the branch (branch_paths_216.txt) in the extraction ext216/, and print its
last lines. TMPDIR must be set by the caller. Writes nothing.
"""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    ext = HERE / "ext216"
    paths = [p for p in (HERE / "branch_paths_216.txt").read_text(encoding="utf-8").splitlines() if p.endswith(".py")]
    proc = subprocess.run([sys.executable, "-B", "util/ad-hoc/2026-10-05_codeql_python_prescreen.py", *paths], cwd=ext, capture_output=True, text=True, check=False)  # nosec B603
    out = (proc.stdout + proc.stderr).strip().splitlines()
    print(f"files passed: {len(paths)}  exit: {proc.returncode}")
    for ln in out[-15:]:
        print("   ", ln[:200])
    return 0


if __name__ == "__main__":
    sys.exit(main())
