# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_count_2360_vs_main.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count ci.yml's unittest commands and AGENTS.md's stated count at #2360's head, main and their merge base, and in the
tree git merge-tree builds from the two, to re-derive Lane 16P-R20B's MINOR 5 after main moved. Run from the juniper-ml
worktree root: python3 tmp/phase16-round34/o/r34_count_2360_vs_main.py [head] [main]
"""

import re
import subprocess
import sys


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=False)


head = sys.argv[1] if len(sys.argv) > 1 else "96c54b9f"
main = sys.argv[2] if len(sys.argv) > 2 else "origin/main"
base = git("merge-base", head, main).stdout.strip()
mt = git("merge-tree", "--write-tree", "--name-only", head, main)
lines = mt.stdout.split("\n")
tree = lines[0]
conflicted = [ln for ln in lines[1:] if ln and not ln.startswith(("Auto-merging", "CONFLICT"))]
print(f"merge-base {base[:8]}; merge-tree exit {mt.returncode}; tree {tree[:8]}; conflicted files: {conflicted}")
for label, rev in (("base", base), ("head", head), ("main", main), ("merged tree", tree)):
    ci = git("show", f"{rev}:.github/workflows/ci.yml").stdout
    agents = git("show", f"{rev}:AGENTS.md").stdout
    n = len(re.findall(r"python3 -m unittest", ci))
    m = re.findall(r"full ordered list of (\d+)", agents)
    print(f"{label:12s} {rev[:12]:12s} ci.yml 'python3 -m unittest' lines={n:4d}  AGENTS.md 'full ordered list of' {m}")
