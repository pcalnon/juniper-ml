# Archived 2026-11-08: Phase 16 review, round 30, The orchestrator of round 30 (its report and lane archives with their excludes, the excluded files' byte comparison, its re-derivation of round 30's findings and of which round-29 tools ran, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on with the banner tool's fix, its citation sweep, its short-line check, its building of the round-30 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r30_build_common_brief.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Assemble round 30's common brief: the new head and "Since the freeze", then round 29's tail with exact edits.
Round 29's ``r29_build_common_brief.py`` with its paths moved to round 30 and its edits replaced by round 30's: the
canopy primary's head at ``af650373`` since 2026-11-06 13:20:50Z (and a missing comma before ``18a49c85``); the
transcripts round 29's record and banners name, with the two that are now in the primary's project directory
(``bd3be8de``, relocated there, and ``7eecef15``) and this round's session's, in the worktree's own project directory
since the session moved into the worktree; the copy of the round-29 reports-in handoff as its writer left it; and the
lanes' scratch under ``tmp/phase16-round30/``. The open PRs' line is filled from ``orch/r30_open_prs.txt`` at the
launch.
Run from the juniper-ml worktree root: python3 tmp/phase16-round30/o/r30_build_common_brief.py <root> <launch HH:MM>
"""

import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
LAUNCH = sys.argv[2]
ORCH = ROOT / "tmp/phase16-round30/orch"
R29 = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR29_common_brief.md"
OUT = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR30_common_brief.md"
text = R29.read_text()
tail = text[text.index("## Sources you may read") :]
EDITS = [
    (
        "2026-10-30 18:18:34Z)\n    `18a49c85` (canopy `main` from 2026-10-29 23:41:18Z, canopy#780, the primary's `origin/main` from 2026-10-30\n"
        "    02:02:50Z to 19:36:23Z, and its head from 18:18:34Z), ",
        "2026-10-30 18:18:34Z),\n    `18a49c85` (canopy `main` from 2026-10-29 23:41:18Z, canopy#780, the primary's `origin/main` from 2026-10-30\n"
        "    02:02:50Z to 19:36:23Z, and its head from 18:18:34Z to 2026-11-06 13:20:50Z), ",
    ),
    (
        "    `af650373` (canopy `main` since 10:48:27Z, canopy#788, and the primary's `origin/main` since 21:03:09Z), all\n"
        "    held locally;\n",
        "    `af650373` (canopy `main` since 10:48:27Z, canopy#788, the primary's `origin/main` since 21:03:09Z, and its\n"
        "    head since 2026-11-06 13:20:50Z), all held locally;\n",
    ),
    (
        "- **The stopping session's notice, and nine transcripts' times and prompts.** Of the round-20 session's transcript,\n",
        "- **The stopping session's notice, and eleven transcripts' times and prompts.** Of the round-20 session's transcript,\n",
    ),
    (
        "  `0b8fa86a-0820-4715-b3e5-d91721b055be.jsonl` and `4b76a357-19bf-45d3-a1b8-e27d34a55c12.jsonl` (all in\n"
        "  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/`), and this round's session's,\n"
        "  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/bd3be8de-efe9-44f3-91c8-e9ec09eb30c5.jsonl`,\n"
        "  read only their names, sizes and times (`stat`);",
        "  `0b8fa86a-0820-4715-b3e5-d91721b055be.jsonl`, `4b76a357-19bf-45d3-a1b8-e27d34a55c12.jsonl`,\n"
        "  `bd3be8de-efe9-44f3-91c8-e9ec09eb30c5.jsonl` and `7eecef15-b23a-41a8-a4e1-5ad5d270154b.jsonl` (all now in\n"
        "  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/`), and this round's session's,\n"
        "  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/3e9964c1-a32e-46f5-8732-e28fde607664.jsonl`,\n"
        "  read only their names, sizes and times (`stat`);",
    ),
    (
        "  `tmp/phase16-round26/orch/r26rp_before_banner.md`, `tmp/phase16-round27/orch/r27rp_before_banner.md` and\n"
        "  `tmp/phase16-round28/orch/r28rp_before_banner.md`, their `stat` too.\n",
        "  `tmp/phase16-round26/orch/r26rp_before_banner.md`, `tmp/phase16-round27/orch/r27rp_before_banner.md`,\n"
        "  `tmp/phase16-round28/orch/r28rp_before_banner.md` and `tmp/phase16-round29/orch/r29rp_before_banner.md`, their\n"
        "  `stat` too.\n",
    ),
    ("tmp/phase16-round29/<your lane>/", "tmp/phase16-round30/<your lane>/"),
]
for old, new in EDITS:
    if tail.count(old) != 1:
        sys.exit(f"edit does not match once: {old[:60]!r} ({tail.count(old)})")
    tail = tail.replace(old, new)
cut, rest = tail.index("## Since the freeze"), tail.index("## Rules")
since = (ORCH / "r30_common_since.md").read_text()
prs = (ORCH / "r30_open_prs.txt").read_text().strip()
for mark, value, times in (("@@LAUNCH@@", LAUNCH, 2), ("@@OPEN_PRS@@", prs, 1)):
    if since.count(mark) != times:
        sys.exit(f"the placeholder {mark} does not occur {times} time(s)")
    since = since.replace(mark, value)
tail = tail[:cut] + since + tail[rest:]
out = (ORCH / "r30_common_head.md").read_text() + "\n" + tail
if "@@" in out:
    sys.exit("a placeholder is left in the brief")
OUT.write_text(out)
print("wrote", OUT, len(OUT.read_text().splitlines()), "lines")
