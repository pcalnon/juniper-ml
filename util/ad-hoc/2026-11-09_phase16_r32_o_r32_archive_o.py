# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_archive_o.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run round 32's lane-``o`` archive (the orchestrator's own scripts in ``tmp/phase16-round32/o/``) through the
orchestrator's wrapper, its label read from ``tmp/phase16-round32/orch/r32_o_label.txt`` and refused over 450
characters; a dry run unless --real is given. Round 31's ``r31_archive_o.py`` with its round argument and docstring
moved to 32 by hand before its first use (the copy had kept "31"; its copied form is
``tmp/phase16-round32/orch/pre_hand/r32_archive_o.py.txt``), its date still an argument. The wrapper writes its full
output to ``o/r32_archive_{dryrun,run}.txt`` itself. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round32/o/r32_archive_o.py <YYYY-MM-DD> [--real] > tmp/phase16-round32/orch/r32_o_archive_{dryrun,run}_stdout.txt
"""

import subprocess  # nosec B404 - runs a repository script
import sys
from pathlib import Path

date = sys.argv[1]
label = Path("tmp/phase16-round32/orch/r32_o_label.txt").read_text(encoding="utf-8").strip()
if len(label) > 450:
    sys.exit(f"label is {len(label)} characters, over 450")
cmd = [sys.executable, "util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py", "--scratch", "tmp/phase16-round32/o", "--round", "32", "--date", date, "--lane", f"o=.={label}"]
if "--real" in sys.argv[2:]:
    cmd.append("--real")
sys.exit(subprocess.run(cmd, check=False).returncode)  # nosec B603 - fixed argv, no shell
