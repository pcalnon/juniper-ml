# Archived 2026-11-08: Phase 16 review, round 31, The orchestrator of round 31 (its report and lane archives with their excludes, the excluded files' byte comparison, the primaries' reflogs and the sessions' activity in the windows of their moves, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 31's findings, its citation sweep by phrase class, its building of the round-31 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r31_archive_o.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run round 31's lane-``o`` archive (the orchestrator's own scripts in ``tmp/phase16-round31/o/``) through the
orchestrator's wrapper, its label read from ``tmp/phase16-round31/orch/r31_o_label.txt`` and refused over 450
characters; a dry run unless --real is given. Round 30's ``r30_archive_o.py`` with its round argument moved to 31 (the
copy had kept "30", moved by hand after ``r31_move_tools.py``) and its date taken as an argument. The wrapper writes its full output to
``o/r31_archive_{dryrun,run}.txt`` itself. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round31/o/r31_archive_o.py <YYYY-MM-DD> [--real] > tmp/phase16-round31/orch/r31_o_archive_{dryrun,run}_stdout.txt
"""

import subprocess  # nosec B404 - runs a repository script
import sys
from pathlib import Path

date = sys.argv[1]
label = Path("tmp/phase16-round31/orch/r31_o_label.txt").read_text(encoding="utf-8").strip()
if len(label) > 450:
    sys.exit(f"label is {len(label)} characters, over 450")
cmd = [sys.executable, "util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py", "--scratch", "tmp/phase16-round31/o", "--round", "31", "--date", date, "--lane", f"o=.={label}"]
if "--real" in sys.argv[2:]:
    cmd.append("--real")
sys.exit(subprocess.run(cmd, check=False).returncode)  # nosec B603 - fixed argv, no shell
