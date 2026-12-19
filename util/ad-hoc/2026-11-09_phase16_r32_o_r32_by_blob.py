# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_by_blob.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 32 (orchestrator): run round 14's archived by-blob classifier
(``util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py``) on round 32's by-content output, giving it
round 32's lanes through the two links in ``tmp/phase16-round32/orch/lanes_as_r14/`` (it hard-codes
``lane16PR14{A,B}``) and every listing in ``tmp/phase16-round32/orch/listings/`` (round 31's 17 and ``1067347f``'s),
sorted, so that no inline command has to expand them (round 31 ran this step by an inline heredoc). Writes the
classifier's output to ``tmp/phase16-round32/r32_unrecognised_by_blob.txt`` and the listings it was given to
``tmp/phase16-round32/orch/r32_listings_args.txt``. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round32/o/r32_by_blob.py
"""

import subprocess  # nosec B404 - runs a repository script with fixed argv
import sys
from pathlib import Path

LISTINGS = sorted(str(p) for p in Path("tmp/phase16-round32/orch/listings").glob("blobs_*.txt"))
if len(LISTINGS) != 18:
    sys.exit(f"expected 18 listings, found {len(LISTINGS)}")
Path("tmp/phase16-round32/orch/r32_listings_args.txt").write_text(" ".join(LISTINGS) + "\n", encoding="utf-8")
cmd = [sys.executable, "util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py", "tmp/phase16-round32/r32_excluded_by_content.txt", "tmp/phase16-round32/orch/lanes_as_r14", *LISTINGS]
r = subprocess.run(cmd, capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
Path("tmp/phase16-round32/r32_unrecognised_by_blob.txt").write_text(r.stdout + r.stderr, encoding="utf-8")
print((r.stdout + r.stderr).strip().splitlines()[-1] if (r.stdout + r.stderr).strip() else "(no output)", f"exit={r.returncode}")
