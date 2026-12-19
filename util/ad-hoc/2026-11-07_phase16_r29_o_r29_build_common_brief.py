# Archived 2026-11-07: Phase 16 review, round 29, The orchestrator of round 29 (its report and lane archives with their excludes, the excluded files' byte comparison, its re-derivation of round 29's findings, of the primaries' reflogs and pulls, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its short-line check, its building of the round-29 pass, and its hand archives of round 28's one-off and of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r29_build_common_brief.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Assemble round 29's common brief: the new head and "Since the freeze", then round 28's tail with exact edits.
Round 28's ``r28_build_common_brief.py`` with its paths moved to round 29 and its edits replaced by round 29's: the
transcripts round 28's pass and banner name, this round's session's among them (in the worktree's own project
directory, since the session moved into the worktree); the copy of the round-28 reports-in handoff as its writer left
it; and the lanes' scratch under ``tmp/phase16-round29/``. The open PRs' line is filled from ``orch/r29_open_prs.txt``
at the launch.
Run from the juniper-ml worktree root: python3 tmp/phase16-round29/o/r29_build_common_brief.py <root> <launch HH:MM>
"""

import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
LAUNCH = sys.argv[2]
ORCH = ROOT / "tmp/phase16-round29/orch"
R28 = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR28_common_brief.md"
OUT = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR29_common_brief.md"
text = R28.read_text()
tail = text[text.index("## Sources you may read") :]
EDITS = [
    (
        "- **The stopping session's notice, and eight transcripts' times and prompts.** Of the round-20 session's\n",
        "- **The stopping session's notice, and nine transcripts' times and prompts.** Of the round-20 session's\n",
    ),
    (
        "  `0b8fa86a-0820-4715-b3e5-d91721b055be.jsonl` and `4b76a357-19bf-45d3-a1b8-e27d34a55c12.jsonl` (all in\n"
        "  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/`), read only their names, sizes and\n"
        "  times (`stat`);",
        "  `0b8fa86a-0820-4715-b3e5-d91721b055be.jsonl` and `4b76a357-19bf-45d3-a1b8-e27d34a55c12.jsonl` (all in\n"
        "  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/`), and this round's session's,\n"
        "  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/bd3be8de-efe9-44f3-91c8-e9ec09eb30c5.jsonl`,\n"
        "  read only their names, sizes and times (`stat`);",
    ),
    (
        "  `tmp/phase16-round26/orch/r26rp_before_banner.md` and `tmp/phase16-round27/orch/r27rp_before_banner.md`, their\n"
        "  `stat` too.\n",
        "  `tmp/phase16-round26/orch/r26rp_before_banner.md`, `tmp/phase16-round27/orch/r27rp_before_banner.md` and\n"
        "  `tmp/phase16-round28/orch/r28rp_before_banner.md`, their `stat` too.\n",
    ),
    ("tmp/phase16-round28/<your lane>/", "tmp/phase16-round29/<your lane>/"),
]
for old, new in EDITS:
    if tail.count(old) != 1:
        sys.exit(f"edit does not match once: {old[:60]!r} ({tail.count(old)})")
    tail = tail.replace(old, new)
cut, rest = tail.index("## Since the freeze"), tail.index("## Rules")
since = (ORCH / "r29_common_since.md").read_text()
prs = (ORCH / "r29_open_prs.txt").read_text().strip()
for mark, value, times in (("@@LAUNCH@@", LAUNCH, 2), ("@@OPEN_PRS@@", prs, 1)):
    if since.count(mark) != times:
        sys.exit(f"the placeholder {mark} does not occur {times} time(s)")
    since = since.replace(mark, value)
tail = tail[:cut] + since + tail[rest:]
out = (ORCH / "r29_common_head.md").read_text() + "\n" + tail
if "@@" in out:
    sys.exit("a placeholder is left in the brief")
OUT.write_text(out)
print("wrote", OUT, len(OUT.read_text().splitlines()), "lines")
