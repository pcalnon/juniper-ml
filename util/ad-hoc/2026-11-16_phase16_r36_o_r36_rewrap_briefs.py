# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_rewrap_briefs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Rewrap round 36's two lane briefs at 118 by the spec builder's rule: each brief's entry-point paragraph and its Part
2 preface (continuation indent 0) and every numbered item (continuation indent 3, or 4 from item 10), through
``r36_rewrap_item.py``; an item is found by its number. Round 36's items have no sub-bullets, so round 35's special
wrap of Lane A's item with sub-bullets is dropped. Each brief's title and first paragraph, with its two long paths,
are left as written. Round 35's form of this tool (the copy tool's copy, kept as
``tmp/phase16-round36/orch/pre_hand/r36_rewrap_briefs.py.copied.txt``), rewritten whole by the fork of session
6d72d0f4 that built round 36's briefs. Run from the juniper-ml worktree root, after ``r36_build_lanes.py``:
    python3 -B tmp/phase16-round36/o/r36_rewrap_briefs.py
"""

import subprocess  # nosec B404 - runs the round's own tool with fixed argv
import sys

D = "reports/e2e-canopy-2026-09-02/drafts"
TOOL = "tmp/phase16-round36/o/r36_rewrap_item.py"
A = f"{D}/lane16PR" + "36A_phase16_port_brief.md"
B = f"{D}/lane16PR" + "36B_phase16_port_brief.md"
JOBS = [
    (A, "Your entry point is **the two passes no lane has reviewed, each against its sources**", "0"),
    (B, "Your entry point is **what round 36's pre-launch pass and round 35's pass now state", "0"),
    (A, "Round 35's pass, its tools, its probes and its lane `o` are archived", "0"),
    (B, "Judge each change as round 35 made it", "0"),
]
JOBS += [(A, f"{n}. **", "3" if n < 10 else "4") for n in range(1, 19)]
JOBS += [(B, f"{n}. **", "3" if n < 10 else "4") for n in range(1, 17)]

for path, prefix, rest in JOBS:
    argv = [sys.executable, "-B", TOOL, path, prefix, "118", rest]
    r = subprocess.run(argv, capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    print(f"{path.rsplit('/', 1)[1][:11]} {prefix[:48]!r}: {(r.stdout or r.stderr).strip()}")
    if r.returncode:
        sys.exit(1)
