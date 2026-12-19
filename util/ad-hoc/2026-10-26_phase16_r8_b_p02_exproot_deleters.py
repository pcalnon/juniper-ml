#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8B (adversarial on round 7's changes: the guard rule, O13, the canopy removal and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p02_exproot_deleters.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R8B probe p02: which tools at f694a450 both reference the experiment root and delete files?

Reads two git-grep outputs written by plain git commands into this lane's scratch directory:
  files_ref_exproot.txt  -- `git grep -l` of juniper-experiments / EXP_RUN_ROOT / RUN_ROOT under util, .claude, scripts, conf, tests
  grep_deletions.txt     -- `git grep -n -E 'rm -rf|rm -f|rmtree|.unlink(|os.remove|find .*-delete'` under util, .claude, scripts, conf
Prints, for each file in both, its deletion lines (path:line: text, text cut at 200 chars). Prints no environment values.
"""
import sys
from pathlib import Path

D = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round8/lane16PR8B"
refs = set()
with open(D / "files_ref_exproot.txt", encoding="utf-8") as fh:
    for line in fh:
        line = line.strip()
        if line:
            refs.add(line.split(":", 1)[1] if line.startswith("f694a450:") else line)
hits = {}
with open(D / "grep_deletions.txt", encoding="utf-8") as fh:
    for line in fh:
        line = line.rstrip("\n")
        if line.startswith("f694a450:"):
            line = line[len("f694a450:"):]
        path, _, rest = line.partition(":")
        if path in refs:
            hits.setdefault(path, []).append(rest[:200])
print(f"files referencing the root: {len(refs)}; of them with a deletion line: {len(hits)}")
for path in sorted(hits):
    print(f"== {path}")
    for h in hits[path]:
        print(f"   {h}")
sys.exit(0)
