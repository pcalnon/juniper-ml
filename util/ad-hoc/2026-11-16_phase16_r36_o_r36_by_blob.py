# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_by_blob.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 36 (orchestrator): run round 14's archived by-blob classifier
(``util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py``) on round 36's by-content output, giving it
round 36's lanes through the two links in ``tmp/phase16-round36/orch/lanes_as_r14/`` (it hard-codes
``lane16PR14{A,B}``) and every listing in ``tmp/phase16-round36/orch/listings/`` (round 35's 26, and, new for round 36,
the reviewed ``b35c3e5e``'s, round 35's freeze ``f89a60a2``'s, ``main``'s ``edea2eb1``'s (Lane 16P-R36B read and
extracted ``main`` there), juniper-cascor's ``f97ea0c5``'s (its fork F2's ``cascor_settings_f97e.py``) and the
pre-launch pass's dangling trial-1 commit ``61d98435``'s (Lane 16P-R36A's ``p1/ext/pass36pre_trial1.py``)), sorted, so
that no inline command has to expand them. Round 35's ``r35_by_blob.py``, copied with its paths and names moved to round
36 by ``r36_copy_tools.py``, then rewritten whole by session 5c37c94e, which archives round 36: its count, 31, and this
docstring (its copied form is ``tmp/phase16-round36/orch/pre_hand/r36_by_blob.py.copied.txt``). Writes the
classifier's output to ``tmp/phase16-round36/r36_unrecognised_by_blob.txt`` and the listings it was given to
``tmp/phase16-round36/orch/r36_listings_args.txt``. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/o/r36_by_blob.py
"""

import subprocess  # nosec B404 - runs a repository script with fixed argv
import sys
from pathlib import Path

LISTINGS = sorted(str(p) for p in Path("tmp/phase16-round36/orch/listings").glob("blobs_*.txt"))
if len(LISTINGS) != 31:
    sys.exit(f"expected 31 listings, found {len(LISTINGS)}")
Path("tmp/phase16-round36/orch/r36_listings_args.txt").write_text(" ".join(LISTINGS) + "\n", encoding="utf-8")
cmd = [sys.executable, "util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py", "tmp/phase16-round36/r36_excluded_by_content.txt", "tmp/phase16-round36/orch/lanes_as_r14", *LISTINGS]
r = subprocess.run(cmd, capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
Path("tmp/phase16-round36/r36_unrecognised_by_blob.txt").write_text(r.stdout + r.stderr, encoding="utf-8")
print((r.stdout + r.stderr).strip().splitlines()[-1] if (r.stdout + r.stderr).strip() else "(no output)", f"exit={r.returncode}")
