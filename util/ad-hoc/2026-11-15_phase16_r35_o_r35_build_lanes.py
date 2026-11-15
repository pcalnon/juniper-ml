# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_build_lanes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35 (the briefs' fork of session 71f42d9f): write round 35's two lane briefs from their sources,
``tmp/phase16-round35/orch/fork_briefs/fb_lane{A,B}_src.md``, each list item on one line, for
``r35_rewrap_briefs.py`` to wrap. Round 34's lane briefs were built by the relaunch fork's ``rl_build_lanes.py``,
which carried round 33's items over as a Part 2 (its copied form is
``tmp/phase16-round35/orch/pre_hand/r35_rl_build_lanes.py.copied.txt``); round 35's lanes review one pass, so each
brief is written whole and nothing is carried. Refuses a source that holds a placeholder (``@@`` or ``%%``), whose
title is not its round-35 lane's, whose scratch path is not under ``tmp/phase16-round35/``, or that names round 34's
common brief before its Part 1 (where a lane is told which common brief to read; since the rebuild on ``9645cbbc``,
Lane A's Part 1 cites round 34's relaunch common brief as evidence, so the check no longer covers the items), and
refuses to overwrite a brief unless ``--replace`` is given. The rebuild on ``9645cbbc`` writes the sources in round 34's
two-part form with ``orch/fork_briefs/fb_rebuild_lane_srcs.py``; this tool's first-build form is kept in
``tmp/phase16-round35/orch/brief_build1/``.
Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round35/o/r35_build_lanes.py [--replace]
"""

import sys
from pathlib import Path

REPLACE = "--replace" in sys.argv[1:]
SRC = Path("tmp/phase16-round35/orch/fork_briefs")
D = Path("reports/e2e-canopy-2026-09-02/drafts")
PAIRS = (("fb_laneA_src.md", "lane16PR" + "35A_phase16_port_brief.md", "Lane 16P-R35A", "lane16PR35A/"), ("fb_laneB_src.md", "lane16PR" + "35B_phase16_port_brief.md", "Lane 16P-R35B", "lane16PR35B/"))

for src, out, label, scratch in PAIRS:
    text = (SRC / src).read_text(encoding="utf-8")
    if "@@" in text or "%%" in text:
        sys.exit(f"{src}: a placeholder is left")
    first = text.split("\n", 1)[0]
    if not first.startswith(f"# {label} ") or f"tmp/phase16-round35/{scratch}" not in text or "lane16PR34_common" in text.split("\n## Part 1", 1)[0]:
        sys.exit(f"{src}: its title, scratch path or common brief's name is not round 35's")
    target = D / out
    if target.exists() and not REPLACE:
        sys.exit(f"refusing to overwrite {target} (give --replace to rebuild it)")
    target.write_text(text, encoding="utf-8")
    print("wrote", target, len(text.split("\n")), "lines")
