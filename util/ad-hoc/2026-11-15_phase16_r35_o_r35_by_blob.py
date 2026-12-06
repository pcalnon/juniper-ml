# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_by_blob.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35 (orchestrator): run round 14's archived by-blob classifier
(``util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py``) on round 35's by-content output, giving it
round 35's lanes through the two links in ``tmp/phase16-round35/orch/lanes_as_r14/`` (it hard-codes
``lane16PR14{A,B}``) and every listing in ``tmp/phase16-round35/orch/listings/`` (round 34's 23, and, new for round 35,
the reviewed ``9645cbbc``'s, round 34's freeze ``57ab577a``'s, and ``main``'s ``12cd4d22``'s, whose files Lane
16P-R35B's fork F1 extracted), sorted, so that no inline command has to expand them. Round 34's ``r34_by_blob.py``,
copied with its paths and names moved to round 35 by ``r35_copy_tools.py``, then rewritten whole by session 74ae8526,
which archives round 35: its count, 26, and this docstring (its copied form is
``tmp/phase16-round35/orch/pre_hand/r35_by_blob.py.copied.txt``). Writes the classifier's output to
``tmp/phase16-round35/r35_unrecognised_by_blob.txt`` and the listings it was given to
``tmp/phase16-round35/orch/r35_listings_args.txt``. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round35/o/r35_by_blob.py
"""

import subprocess  # nosec B404 - runs a repository script with fixed argv
import sys
from pathlib import Path

LISTINGS = sorted(str(p) for p in Path("tmp/phase16-round35/orch/listings").glob("blobs_*.txt"))
if len(LISTINGS) != 26:
    sys.exit(f"expected 26 listings, found {len(LISTINGS)}")
Path("tmp/phase16-round35/orch/r35_listings_args.txt").write_text(" ".join(LISTINGS) + "\n", encoding="utf-8")
cmd = [sys.executable, "util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py", "tmp/phase16-round35/r35_excluded_by_content.txt", "tmp/phase16-round35/orch/lanes_as_r14", *LISTINGS]
r = subprocess.run(cmd, capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
Path("tmp/phase16-round35/r35_unrecognised_by_blob.txt").write_text(r.stdout + r.stderr, encoding="utf-8")
print((r.stdout + r.stderr).strip().splitlines()[-1] if (r.stdout + r.stderr).strip() else "(no output)", f"exit={r.returncode}")
