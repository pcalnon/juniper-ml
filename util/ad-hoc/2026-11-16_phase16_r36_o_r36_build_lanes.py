# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_build_lanes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 36 (the fork of session 6d72d0f4 that built round 36's briefs on ``b35c3e5e``): write round 36's two lane
briefs from their sources, ``tmp/phase16-round36/orch/fork_briefs/fb_lane{A,B}_src.md``, each list item on one line,
for ``r36_rewrap_briefs.py`` to wrap. The sources are written by ``r36_fb_rebuild_lane_srcs.py`` in round 35's
two-part form (Part 1 round 36's pre-launch pass, Part 2 round 35's pass). Round 35's form of this tool, its names and
labels moved by hand, its checks kept: refuses a source that holds a placeholder (``@@`` or ``%%``), whose title is
not its round-36 lane's, whose scratch path is not under ``tmp/phase16-round36/``, or that names round 35's common
brief before its Part 1 (where a lane is told which common brief to read; the items may cite round 35's briefs as
evidence), and refuses to overwrite a brief unless ``--replace`` is given. Its copied form is
``tmp/phase16-round36/orch/pre_hand/r36_build_lanes.py.copied.txt``. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/o/r36_build_lanes.py [--replace]
"""

import sys
from pathlib import Path

REPLACE = "--replace" in sys.argv[1:]
SRC = Path("tmp/phase16-round36/orch/fork_briefs")
D = Path("reports/e2e-canopy-2026-09-02/drafts")
PAIRS = (("fb_laneA_src.md", "lane16PR" + "36A_phase16_port_brief.md", "Lane 16P-R36A", "lane16PR36A/"), ("fb_laneB_src.md", "lane16PR" + "36B_phase16_port_brief.md", "Lane 16P-R36B", "lane16PR36B/"))

for src, out, label, scratch in PAIRS:
    text = (SRC / src).read_text(encoding="utf-8")
    if "@@" in text or "%%" in text:
        sys.exit(f"{src}: a placeholder is left")
    first = text.split("\n", 1)[0]
    before = text.split("\n## Part 1", 1)[0]
    if not first.startswith(f"# {label} ") or f"tmp/phase16-round36/{scratch}" not in text or "lane16PR35_common" in before or "lane16PR36_common_brief.md" not in before:
        sys.exit(f"{src}: its title, scratch path or common brief's name is not round 36's")
    target = D / out
    if target.exists() and not REPLACE:
        sys.exit(f"refusing to overwrite {target} (give --replace to rebuild it)")
    target.write_text(text, encoding="utf-8")
    print("wrote", target, len(text.split("\n")), "lines")
