# Archived 2026-11-08: Phase 16 review, round 31, The orchestrator of round 31 (its report and lane archives with their excludes, the excluded files' byte comparison, the primaries' reflogs and the sessions' activity in the windows of their moves, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 31's findings, its citation sweep by phrase class, its building of the round-31 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r31_rd_count_suites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork of round 31's pass (re-derivation): for each revision given, AGENTS.md's "full ordered list of N" figure and
ci.yml's count of lines holding ``python3 -m unittest``. Reads git objects only; writes nothing.
    python3 -B tmp/phase16-round31/orch/fork_rd/count_suites.py <rev> [<rev> ...]
"""

import re
import subprocess  # nosec B404 - runs git show with fixed argv
import sys


def show(rev, path):
    r = subprocess.run(["git", "show", f"{rev}:{path}"], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    return r.stdout if r.returncode == 0 else None


for rev in sys.argv[1:]:
    agents = show(rev, "AGENTS.md")
    ci = show(rev, ".github/workflows/ci.yml")
    m = re.findall(r"full ordered list of (\d+)", agents or "")
    n_ci = sum(1 for ln in (ci or "").splitlines() if "python3 -m unittest" in ln)
    print(f"{rev}: AGENTS.md {m} ci.yml unittest lines {n_ci}")
