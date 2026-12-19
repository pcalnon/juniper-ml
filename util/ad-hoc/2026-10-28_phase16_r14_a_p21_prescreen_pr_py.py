#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14A (replay and re-derivation of round 13's pass, records, probes, the G5 tool's three new refusals and the archive of round 12's rebuild check) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p21_prescreen_pr_py.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R14A p21: run c5bb0300's CodeQL prescreen over every .py path the PR changes
(``git diff --name-only f694a450 c5bb0300``, saved as paths_f694_c5bb.txt), from the extraction ext/c5bb0300."""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE / "ext" / "c5bb0300"


def main():
    paths = [ln.strip() for ln in (HERE / "paths_f694_c5bb.txt").read_text(encoding="utf-8").splitlines() if ln.strip().endswith(".py")]
    r = subprocess.run([sys.executable, "-B", "util/ad-hoc/2026-10-05_codeql_python_prescreen.py", *paths], cwd=ROOT, capture_output=True, text=True)
    out = r.stdout.splitlines()
    print(len(paths), "files; rc", r.returncode, "|", out[-1] if out else "")
    for ln in out[:-1][:10]:
        print("  ", ln)


if __name__ == "__main__":
    main()
