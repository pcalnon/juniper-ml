# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_archive_o.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run round 36's lane-``o`` archive (the orchestrator's own scripts in ``tmp/phase16-round36/o/``) through the
orchestrator's wrapper, its label read from ``tmp/phase16-round36/orch/r36_o_label.txt`` and refused over 450
characters; a dry run unless --real is given. Round 35's ``r35_archive_o.py``, copied by ``r36_copy_tools.py`` with its
paths and names moved to round 36 but its round argument and docstring still round 35's, rewritten whole for round 36
before its first use by session 5c37c94e, which writes round 36's pass (its copied form is
``tmp/phase16-round36/orch/pre_hand/r36_archive_o.py.copied.txt``), its date still an argument. The wrapper reads its
blob listings from ``o/blobs/``, a link to ``tmp/phase16-round36/blobs/`` (50), and writes its full output to
``o/r36_archive_{dryrun,run}.txt`` itself. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/o/r36_archive_o.py <YYYY-MM-DD> [--real] > tmp/phase16-round36/orch/r36_o_archive_{dryrun,run}_stdout.txt
"""

import subprocess  # nosec B404 - runs a repository script
import sys
from pathlib import Path

date = sys.argv[1]
label = Path("tmp/phase16-round36/orch/r36_o_label.txt").read_text(encoding="utf-8").strip()
if len(label) > 450:
    sys.exit(f"label is {len(label)} characters, over 450")
cmd = [sys.executable, "util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py", "--scratch", "tmp/phase16-round36/o", "--round", "36", "--date", date, "--lane", f"o=.={label}"]
if "--real" in sys.argv[2:]:
    cmd.append("--real")
sys.exit(subprocess.run(cmd, check=False).returncode)  # nosec B603 - fixed argv, no shell
