# Archived 2026-11-01: Phase 16 review, round 21, The orchestrator of round 21 (its assembly of the round-21 common brief, its runs of the report and lane archives with their excludes, its re-derivation of round 21's findings at source, of #2360's conflicts with main, the branch's overlap with main and the stopping session's notice, its diff controls, its width gate, and its building of the round-21 pass from a span-safe spec with the builder's q wrap, # test and window ends fixed) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r21_count_2360_vs_main.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count ci.yml's unittest commands and AGENTS.md's stated count at #2360's head, main and their merge base, and in the
tree git merge-tree builds from the two, to re-derive Lane 16P-R20B's MINOR 5 after main moved. Run from the juniper-ml
worktree root: python3 tmp/phase16-round20/o/r20_count_2360_vs_main.py [head] [main]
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
