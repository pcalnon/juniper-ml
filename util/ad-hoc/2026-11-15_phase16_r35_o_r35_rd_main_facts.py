# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_rd_main_facts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35's pass (drafting fork of session 74ae8526): at a commit, print the blobs of the scripts h1025's landing and
step 2 pin or name, and of gate G-TMP's checker and baseline, beside their blobs at ``9645cbbc``; ``AGENTS.md``'s count
of suites ("full ordered list of N"); and ``.github/workflows/ci.yml``'s ``tests`` job line and its ``needs:`` line by
number. Read-only (``git rev-parse`` and ``git show``). Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round35/orch/fork_rd/rd_main_facts.py <commit>
"""

import re
import subprocess  # nosec B404 - runs git with fixed argv
import sys

PATHS = [
    "util/isolated_stack.bash", "util/juniper_repo_tmp.bash", "util/reap_pytest_orphans.bash",
    "util/ad-hoc/2026-09-04_canopy_verify_instance.bash", "util/recurrence_env_preflight.bash",
    "util/ad-hoc/2026-09-24_push_phase9_signed_groups.py", "util/push_signed_commit.py", "util/open_signed_pr.py",
    "util/safe_merge.py", "util/wait_for_checks.py", "util/tmp_path_literal_check.py", "conf/tmp_path_literal_baseline.json",
]


def git(*argv):
    return subprocess.run(["git", *argv], capture_output=True, text=True, check=False).stdout  # nosec B603 B607


commit = sys.argv[1]
for p in PATHS:
    at, base = git("rev-parse", f"{commit}:{p}").strip()[:8], git("rev-parse", f"9645cbbc:{p}").strip()[:8]
    print(f"{p}: {at} at {commit}, {base} at 9645cbbc, {'same' if at == base else 'DIFFERENT'}")
agents = git("show", f"{commit}:AGENTS.md")
m = re.search(r"full ordered list of (\d+)", agents)
print(f"AGENTS.md: full ordered list of {m.group(1) if m else '?'}")
ci = git("show", f"{commit}:.github/workflows/ci.yml").split("\n")
for n, ln in enumerate(ci, 1):
    if re.match(r"^  tests:\s*$", ln) or (re.match(r"^    needs: \[pre-commit\]", ln) and 170 < n < 200):
        print(f"ci.yml:{n}: {ln.strip()}")
