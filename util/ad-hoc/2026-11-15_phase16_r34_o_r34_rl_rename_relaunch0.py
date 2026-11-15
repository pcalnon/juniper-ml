# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_rl_rename_relaunch0.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34's relaunch (fork of session 07e7105d, phase 3): keep the first relaunch read (2026-11-13 00:24:27Z to
00:26:32Z) beside the build-time one. Every file of ``tmp/phase16-round34/orch/`` and its ``pass_facts/`` whose name
holds the suffix ``_relaunch`` (before ``.txt``, or before ``_stdout.txt``) is renamed to the suffix ``_relaunch0``,
so that the read made right before the briefs' build can take the suffix ``relaunch`` that the brief cites. Refuses
to overwrite. Prints each rename. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/orch/fork_relaunch/rl_rename_relaunch0.py
"""

import re
import sys
from pathlib import Path

ORCH = Path("tmp/phase16-round34/orch")
PAT = re.compile(r"_relaunch(?=(_stdout)?\.txt$)")
n = 0
for d in (ORCH, ORCH / "pass_facts"):
    for p in sorted(d.iterdir()):
        if not p.is_file() or not PAT.search(p.name):
            continue
        q = p.with_name(PAT.sub("_relaunch0", p.name))
        if q.exists():
            sys.exit(f"refusing to overwrite {q}")
        p.rename(q)
        n += 1
        print(f"{p.name} -> {q.name}")
print(f"renamed {n} files")
