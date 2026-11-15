# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_archive_o.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run round 34's lane-``o`` archive (the orchestrator's own scripts in ``tmp/phase16-round34/o/``) through the
orchestrator's wrapper, its label read from ``tmp/phase16-round34/orch/r34_o_label.txt`` and refused over 450
characters; a dry run unless --real is given. Round 33's ``r33_archive_o.py`` with its round argument and docstring
moved to 34 by hand before its first use, by the session that froze round 33 (the copy had kept "33"; its copied
form is ``tmp/phase16-round34/orch/pre_hand/r34_archive_o.py.txt``), its date still an argument. The wrapper writes its full
output to ``o/r34_archive_{dryrun,run}.txt`` itself. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_archive_o.py <YYYY-MM-DD> [--real] > tmp/phase16-round34/orch/r34_o_archive_{dryrun,run}_stdout.txt
"""

import subprocess  # nosec B404 - runs a repository script
import sys
from pathlib import Path

date = sys.argv[1]
label = Path("tmp/phase16-round34/orch/r34_o_label.txt").read_text(encoding="utf-8").strip()
if len(label) > 450:
    sys.exit(f"label is {len(label)} characters, over 450")
cmd = [sys.executable, "util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py", "--scratch", "tmp/phase16-round34/o", "--round", "34", "--date", date, "--lane", f"o=.={label}"]
if "--real" in sys.argv[2:]:
    cmd.append("--real")
sys.exit(subprocess.run(cmd, check=False).returncode)  # nosec B603 - fixed argv, no shell
