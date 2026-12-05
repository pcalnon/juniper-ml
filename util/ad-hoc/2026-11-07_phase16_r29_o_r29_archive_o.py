# Archived 2026-11-07: Phase 16 review, round 29, The orchestrator of round 29 (its report and lane archives with their excludes, the excluded files' byte comparison, its re-derivation of round 29's findings, of the primaries' reflogs and pulls, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its short-line check, its building of the round-29 pass, and its hand archives of round 28's one-off and of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r29_archive_o.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run round 29's lane-``o`` archive (the orchestrator's own scripts in ``tmp/phase16-round29/o/``) through the
orchestrator's wrapper, its label read from ``tmp/phase16-round29/orch/r29_o_label.txt`` and refused over 450
characters; a dry run unless --real is given. The wrapper writes its full output to ``o/r29_archive_{dryrun,run}.txt``
itself. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round29/o/r29_archive_o.py [--real] > tmp/phase16-round29/orch/r29_o_archive_{dryrun,run}_stdout.txt
"""

import subprocess  # nosec B404 - runs a repository script
import sys
from pathlib import Path

label = Path("tmp/phase16-round29/orch/r29_o_label.txt").read_text(encoding="utf-8").strip()
if len(label) > 450:
    sys.exit(f"label is {len(label)} characters, over 450")
cmd = [sys.executable, "util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py", "--scratch", "tmp/phase16-round29/o", "--round", "29", "--date", "2026-11-07", "--lane", f"o=.={label}"]
if "--real" in sys.argv[1:]:
    cmd.append("--real")
sys.exit(subprocess.run(cmd, check=False).returncode)  # nosec B603 - fixed argv, no shell
