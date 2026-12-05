#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4B (adversarial on round 3's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p15_reflog_only.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4B probe 15: what this worktree's HEAD reflog and docs/canopy-e2e-phase12's reflog hold that no ref holds.

Inputs (plain git output in freeze/): reflog_this_head.txt (git log -g HEAD), reflog_phase12.txt
(git log -g refs/heads/docs/canopy-e2e-phase12), revlist_all.txt (git rev-list --all), revlist_1c38.txt
(git rev-list 1c38266a), revlist_1010_local.txt (git rev-list 2a69b817..1c38266a).
Prints each reflog entry whose commit is reachable from no ref (lost if that reflog goes), and checks that the
2026-10-10 review's cited commits are all among the 13 local commits behind 1c38266a.
"""
import sys
from pathlib import Path

D = Path(sys.argv[1]) / "freeze"
allc = set((D / "revlist_all.txt").read_text().split())
c1c38 = set((D / "revlist_1c38.txt").read_text().split())
local13 = (D / "revlist_1010_local.txt").read_text().split()
for name in ("reflog_this_head.txt", "reflog_phase12.txt"):
    rows = [ln.split(" ", 2) for ln in (D / name).read_text(encoding="utf-8").splitlines() if ln]
    orphan = [(h[:8], sel, msg[:110]) for h, sel, msg in rows if h not in allc]
    print(f"{name}: {len(rows)} entries, {len(orphan)} reachable from no ref")
    for o in orphan:
        print("   ", o)
    off1c38 = [(h[:8], sel) for h, sel, _m in rows if h not in c1c38]
    print(f"   entries not in 1c38266a's history: {len(off1c38)} {off1c38[:6]}")
cited = ["9d514232", "4dc1c917", "3a929ce9", "5996ef22", "7942895d", "3e755469", "edf8984a", "2df398ec", "2c7fdd57", "80b059b7",
         "a0c731e2", "cb8f792c", "1c38266a"]
print("13 local commits 2a69b817..1c38266a:", len(local13))
print("cited 10-10 commits among them:", sum(any(x.startswith(c) for x in local13) for c in cited), "of", len(cited))
