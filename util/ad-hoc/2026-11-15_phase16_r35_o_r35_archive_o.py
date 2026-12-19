# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_archive_o.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run round 35's lane-``o`` archive (the orchestrator's own scripts in ``tmp/phase16-round35/o/``) through the
orchestrator's wrapper, its label read from ``tmp/phase16-round35/orch/r35_o_label.txt`` and refused over 450
characters; a dry run unless --real is given. Round 34's ``r34_archive_o.py``, copied by ``r35_copy_tools.py`` with its
paths and names moved to round 35 but its round argument and docstring still round 34's, rewritten whole for round 35
before its first use by session 74ae8526, which writes round 35's pass (its copied form is
``tmp/phase16-round35/orch/pre_hand/r35_archive_o.py.copied.txt``), its date still an argument. The wrapper reads its
blob listings from ``o/blobs/``, a link to ``tmp/phase16-round35/blobs/`` (48), and writes its full output to
``o/r35_archive_{dryrun,run}.txt`` itself. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round35/o/r35_archive_o.py <YYYY-MM-DD> [--real] > tmp/phase16-round35/orch/r35_o_archive_{dryrun,run}_stdout.txt
"""

import subprocess  # nosec B404 - runs a repository script
import sys
from pathlib import Path

date = sys.argv[1]
label = Path("tmp/phase16-round35/orch/r35_o_label.txt").read_text(encoding="utf-8").strip()
if len(label) > 450:
    sys.exit(f"label is {len(label)} characters, over 450")
cmd = [sys.executable, "util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py", "--scratch", "tmp/phase16-round35/o", "--round", "35", "--date", date, "--lane", f"o=.={label}"]
if "--real" in sys.argv[2:]:
    cmd.append("--real")
sys.exit(subprocess.run(cmd, check=False).returncode)  # nosec B603 - fixed argv, no shell
