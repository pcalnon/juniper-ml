# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_by_blob.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34 (orchestrator): run round 14's archived by-blob classifier
(``util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py``) on round 34's by-content output, giving it
round 34's lanes through the two links in ``tmp/phase16-round34/orch/lanes_as_r14/`` (it hard-codes
``lane16PR14{A,B}``) and every listing in ``tmp/phase16-round34/orch/listings/`` (round 33's 19, ``4963cb52``'s, and,
for the relaunch's lanes, the reviewed ``1e5ac104``'s and ``main``'s ``187e3258``'s and ``f9582a74``'s, whose files
the lanes' merged trees copy), sorted, so that no inline command has to expand them (round 31 ran this step by an
inline heredoc). Round 33's ``r33_by_blob.py`` with its count, 20, and this docstring moved to round 34 by hand by the
Edit tool, by the session that froze round 33 (its copied form is ``tmp/phase16-round34/orch/pre_hand/r34_by_blob.py.txt``),
then its count moved to 23 and this docstring widened by the Edit tool by session 0fe90bb3, which archives the
relaunch (its form before that, ``orch/pre_hand/r34_by_blob.py.launch1.txt``). Writes the
classifier's output to ``tmp/phase16-round34/r34_unrecognised_by_blob.txt`` and the listings it was given to
``tmp/phase16-round34/orch/r34_listings_args.txt``. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_by_blob.py
"""

import subprocess  # nosec B404 - runs a repository script with fixed argv
import sys
from pathlib import Path

LISTINGS = sorted(str(p) for p in Path("tmp/phase16-round34/orch/listings").glob("blobs_*.txt"))
if len(LISTINGS) != 23:
    sys.exit(f"expected 23 listings, found {len(LISTINGS)}")
Path("tmp/phase16-round34/orch/r34_listings_args.txt").write_text(" ".join(LISTINGS) + "\n", encoding="utf-8")
cmd = [sys.executable, "util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py", "tmp/phase16-round34/r34_excluded_by_content.txt", "tmp/phase16-round34/orch/lanes_as_r14", *LISTINGS]
r = subprocess.run(cmd, capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
Path("tmp/phase16-round34/r34_unrecognised_by_blob.txt").write_text(r.stdout + r.stderr, encoding="utf-8")
print((r.stdout + r.stderr).strip().splitlines()[-1] if (r.stdout + r.stderr).strip() else "(no output)", f"exit={r.returncode}")
