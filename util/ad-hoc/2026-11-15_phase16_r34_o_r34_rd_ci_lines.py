# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_rd_ci_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34's fork: print, for each commit named, the job keys of ``.github/workflows/ci.yml`` with their lines, every
``needs:`` line, and the lines naming the G-TMP checker, the Security Scan job or its gitleaks self-test. Reads git
objects only; writes nothing. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/orch/fork_rd/rd_ci_lines.py <commit> [<commit> ...]
"""

import re
import subprocess  # nosec B404 - fixed git read commands
import sys

KEYS = re.compile(r"^  [a-z][a-z0-9_-]*:\s*$")
HITS = re.compile(r"needs:|name: (Security Scan|Pre-commit|Regression Tests)|Gitleaks rule self-test|RealEngine|tmp_path_literal|^\s+ref:")


def main():
    for c in sys.argv[1:]:
        r = subprocess.run(["git", "show", f"{c}:.github/workflows/ci.yml"], capture_output=True, text=True, check=False)  # nosec B603 B607
        lines = r.stdout.splitlines()
        print(f"== {c}: {len(lines)} lines")
        in_jobs = False
        for n, ln in enumerate(lines, 1):
            if ln.startswith("jobs:"):
                in_jobs = True
            if in_jobs and KEYS.match(ln):
                print(f"  {n}: job {ln.strip()}")
            elif HITS.search(ln):
                print(f"  {n}: {ln.strip()[:140]}")


if __name__ == "__main__":
    main()
