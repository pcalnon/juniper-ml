# Archived 2026-11-03: Phase 16 review, round 24, The orchestrator of round 24 (its round-24 common brief, its report and lane archives with their excludes, its re-derivation of round 24's findings, of the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, and its building of the round-24 pass with its builder's attribution put back) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r24_build_common_brief.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Assemble round 24's common brief: the new head and "Since the freeze", then round 23's tail with exact edits.
Round 23's ``r23_build_common_brief.py`` with its paths moved to round 24 and its edits replaced by round 24's: canopy
``main``'s ``3729b0d6`` among the revisions, the transcripts and handoff copies round 23's pass names, a read-only
juniper-cascor-client source for the REST ``PATCH`` claim, and the lanes' scratch under ``tmp/phase16-round24/``.
Run from the juniper-ml worktree root: python3 tmp/phase16-round24/o/r24_build_common_brief.py <root> <launch HH:MM>
"""

import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
LAUNCH = sys.argv[2]
ORCH = ROOT / "tmp/phase16-round24/orch"
R23 = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR23_common_brief.md"
OUT = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR24_common_brief.md"
JUNIPER = str(Path.home()) + "/Development/python/Juniper/"

text = R23.read_text()
tail = text[text.index("## Sources you may read") :]
EDITS = [
    (
        "    02:02:50Z to 19:36:23Z, and its head from 18:18:34Z) and `63fe4b6d` (canopy `main` from 19:36:03Z, canopy#781,\n"
        "    and the primary's `origin/main` from 19:36:23Z), all held locally;\n",
        "    02:02:50Z to 19:36:23Z, and its head from 18:18:34Z), `63fe4b6d` (canopy `main` from 19:36:03Z to 2026-11-03\n"
        "    14:48:09Z, canopy#781, and the primary's `origin/main` from 2026-10-30 19:36:23Z) and `3729b0d6` (canopy `main`\n"
        "    since, canopy#787), all held locally;\n",
    ),
    (
        "- **The canopy verify worktrees' files**",
        "- **juniper-cascor-client**, the primary at `" + JUNIPER + "juniper-cascor-client`. Read it\n"
        "  ONLY with `git -C … log`, `… rev-parse …` and `… show <rev>:<path>`. Never check out, fetch, pull or write there.\n"
        "- **The canopy verify worktrees' files**",
    ),
    (
        "- **The stopping session's notice, and two transcripts' times.**",
        "- **The stopping session's notice, and three transcripts' times.**",
    ),
    (
        "  08:22:46Z, by a script of your own that prints that record's prompt text and nothing else. Of\n"
        "  `23936b77-11f3-43ee-a559-284680447d4e.jsonl` and `4aa6f553-1e7b-4d5d-b740-c45dc2894dd3.jsonl` (both in\n"
        "  `…--claude-worktrees-distributed-giggling-clarke/`), read only their names, sizes and times (`stat`), and of\n"
        "  each its records' `type` and `timestamp` keys; of `tmp/phase16-round22/orch/r22rp_before_banner.md`, its\n"
        "  `stat` too.\n",
        "  08:22:46Z, by a script of your own that prints that record's prompt text and nothing else. Of\n"
        "  `4aa6f553-1e7b-4d5d-b740-c45dc2894dd3.jsonl` (in `…--claude-worktrees-distributed-giggling-clarke/`), and of\n"
        "  `9adbbd54-a80e-40e9-a5ad-6c6099efbf49.jsonl` and `e58a9d38-6e8a-4742-b9f3-160456daa869.jsonl` (both in\n"
        "  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/`), read only their names, sizes and\n"
        "  times (`stat`), and of each its records' `type` and `timestamp` keys; of\n"
        "  `tmp/phase16-round23/orch/r23rp_before_banner.md` and `tmp/phase16-round23/orch/h1103_before_banner.md`, their\n"
        "  `stat` too.\n",
    ),
    ("tmp/phase16-round23/<your lane>/", "tmp/phase16-round24/<your lane>/"),
]
for old, new in EDITS:
    if tail.count(old) != 1:
        sys.exit(f"edit does not match once: {old[:60]!r} ({tail.count(old)})")
    tail = tail.replace(old, new)
cut, rest = tail.index("## Since the freeze"), tail.index("## Rules")
since = (ORCH / "r24_common_since.md").read_text()
if since.count("@@LAUNCH@@") != 1:
    sys.exit("the launch placeholder does not occur once")
tail = tail[:cut] + since.replace("@@LAUNCH@@", LAUNCH) + tail[rest:]
OUT.write_text((ORCH / "r24_common_head.md").read_text() + "\n" + tail)
print("wrote", OUT, len(OUT.read_text().splitlines()), "lines")
