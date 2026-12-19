# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'fc_otoolsran_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 35 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 35's lane-o archive had run.
"""Round 35's check fork: check the OTOOLSRAN draft's sets against the tools-run count. The draft's "never ran" list
(every ``r35_*.py`` named after "thirty-seven never ran") must equal the count's NEVER set less the fifteen named as
"through another" and the twenty-nine fork probes (``r35_{fb,fp,ft,rd}_*``); the "through another" set must be NEVER
too; the RAN set must hold 37; the draft must hold no ``@@``. Prints each set's size and any difference. Read-only.
Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round35/orch/fork_check/fc_otoolsran_check.py
"""

import re
from pathlib import Path

F = Path("tmp/phase16-round35/orch/fork_check")
runs = (F / "fc_tools_run_1334.txt").read_text(encoding="utf-8").splitlines()
ran = {ln.split()[1] for ln in runs if ln.startswith("RAN")}
never = {ln.split()[1] for ln in runs if ln.startswith("NEVER")}
draft = (F / "otoolsran_draft.txt").read_text(encoding="utf-8")
through = {"r35_head_reflogs.py", "r35_main_overlap.py", "r35_count_2360_vs_main.py", "r35_open_pr_paths.py",
           "r35_2360_shared.py", "r35_build_pass.py", "r35_pre_build_pass.py", "r35_width_gate.py",
           "r35_gtmp_branch_count.py", "r35_spec_build.py", "r35_wrap_q.py", "r35_rewrap_item.py", "r35_fill_facts.py",
           "r35_banners.py", "r35_para_sweep.py"}
forks = {n for n in never if re.match(r"r35_(fb|fp|ft|rd)_", n)}
never_part = draft.split("thirty-seven never ran", 1)[1]
listed = set(re.findall(r"`(r35_[A-Za-z0-9_]+\.(?:py|bash))`", never_part))
expected = never - through - forks
print(f"RAN {len(ran)}; NEVER {len(never)}; through another {len(through)} (all NEVER: {through <= never}); fork probes {len(forks)}")
print(f"never-ran list in the draft: {len(listed)}; expected {len(expected)}; equal: {listed == expected}")
print(f"in the draft not expected: {sorted(listed - expected)}; expected not in the draft: {sorted(expected - listed)}")
print(f"'@@' in the draft: {'@@' in draft}; total {len(ran) + len(through) + len(forks) + len(expected)}")
