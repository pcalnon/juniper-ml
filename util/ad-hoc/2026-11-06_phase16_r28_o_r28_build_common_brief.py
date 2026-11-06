# Archived 2026-11-06: Phase 16 review, round 28, The orchestrator of round 28 (its round-28 common brief and lane launches, its report and lane archives with their excludes, its re-derivation of round 28's findings, of other sessions' transcripts, of the primaries' reflogs and pulls, the open PRs' paths and #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, its building of the round-28 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r28_build_common_brief.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Assemble round 28's common brief: the new head and "Since the freeze", then round 27's tail with exact edits.
Round 27's ``r27_build_common_brief.py`` with its paths moved to round 28 and its edits replaced by round 28's: the
transcripts round 27's pass and banner name, this round's session's among them; the copy of the round-27 reports-in
handoff as its writer left it; and the lanes' scratch under ``tmp/phase16-round28/``. The open PRs' line is filled
from ``orch/r28_open_prs.txt`` at the launch.
Run from the juniper-ml worktree root: python3 tmp/phase16-round28/o/r28_build_common_brief.py <root> <launch HH:MM>
"""

import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
LAUNCH = sys.argv[2]
ORCH = ROOT / "tmp/phase16-round28/orch"
R27 = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR27_common_brief.md"
OUT = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR28_common_brief.md"

text = R27.read_text()
tail = text[text.index("## Sources you may read") :]
EDITS = [
    (
        "- **The stopping session's notice, and seven transcripts' times and prompts.** Of the round-20 session's\n",
        "- **The stopping session's notice, and eight transcripts' times and prompts.** Of the round-20 session's\n",
    ),
    (
        "  `efa7ae40-de20-403d-994a-314f60fc42b2.jsonl`, `e057d6d5-4bfd-46d6-a9e7-c2e68b8c08ed.jsonl` and\n"
        "  `0b8fa86a-0820-4715-b3e5-d91721b055be.jsonl` (all in\n",
        "  `efa7ae40-de20-403d-994a-314f60fc42b2.jsonl`, `e057d6d5-4bfd-46d6-a9e7-c2e68b8c08ed.jsonl`,\n"
        "  `0b8fa86a-0820-4715-b3e5-d91721b055be.jsonl` and `4b76a357-19bf-45d3-a1b8-e27d34a55c12.jsonl` (all in\n",
    ),
    (
        "  `tmp/phase16-round25/orch/r25rp_before_banner.md`, `tmp/phase16-round26/orch/r25f_before_banner.md` and\n"
        "  `tmp/phase16-round26/orch/r26rp_before_banner.md`, their `stat` too.\n",
        "  `tmp/phase16-round25/orch/r25rp_before_banner.md`, `tmp/phase16-round26/orch/r25f_before_banner.md`,\n"
        "  `tmp/phase16-round26/orch/r26rp_before_banner.md` and `tmp/phase16-round27/orch/r27rp_before_banner.md`, their\n"
        "  `stat` too.\n",
    ),
    ("tmp/phase16-round27/<your lane>/", "tmp/phase16-round28/<your lane>/"),
]
for old, new in EDITS:
    if tail.count(old) != 1:
        sys.exit(f"edit does not match once: {old[:60]!r} ({tail.count(old)})")
    tail = tail.replace(old, new)
cut, rest = tail.index("## Since the freeze"), tail.index("## Rules")
since = (ORCH / "r28_common_since.md").read_text()
prs = (ORCH / "r28_open_prs.txt").read_text().strip()
for mark, value, times in (("@@LAUNCH@@", LAUNCH, 2), ("@@OPEN_PRS@@", prs, 1)):
    if since.count(mark) != times:
        sys.exit(f"the placeholder {mark} does not occur {times} time(s)")
    since = since.replace(mark, value)
tail = tail[:cut] + since + tail[rest:]
out = (ORCH / "r28_common_head.md").read_text() + "\n" + tail
if "@@" in out:
    sys.exit("a placeholder is left in the brief")
OUT.write_text(out)
print("wrote", OUT, len(OUT.read_text().splitlines()), "lines")
