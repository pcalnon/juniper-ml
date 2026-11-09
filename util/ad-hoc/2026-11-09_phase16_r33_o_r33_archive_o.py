# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_archive_o.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run round 33's lane-``o`` archive (the orchestrator's own scripts in ``tmp/phase16-round33/o/``) through the
orchestrator's wrapper, its label read from ``tmp/phase16-round33/orch/r33_o_label.txt`` and refused over 450
characters; a dry run unless --real is given. Round 32's ``r32_archive_o.py`` with its round argument and docstring
moved to 33 by hand before its first use (the copy had kept "32"; its copied form is
``tmp/phase16-round33/orch/pre_hand/r33_archive_o.py.txt``), its date still an argument. The wrapper writes its full
output to ``o/r33_archive_{dryrun,run}.txt`` itself. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round33/o/r33_archive_o.py <YYYY-MM-DD> [--real] > tmp/phase16-round33/orch/r33_o_archive_{dryrun,run}_stdout.txt
"""

import subprocess  # nosec B404 - runs a repository script
import sys
from pathlib import Path

date = sys.argv[1]
label = Path("tmp/phase16-round33/orch/r33_o_label.txt").read_text(encoding="utf-8").strip()
if len(label) > 450:
    sys.exit(f"label is {len(label)} characters, over 450")
cmd = [sys.executable, "util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py", "--scratch", "tmp/phase16-round33/o", "--round", "33", "--date", date, "--lane", f"o=.={label}"]
if "--real" in sys.argv[2:]:
    cmd.append("--real")
sys.exit(subprocess.run(cmd, check=False).returncode)  # nosec B603 - fixed argv, no shell
