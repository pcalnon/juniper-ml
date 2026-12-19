# Archived 2026-11-03: Phase 16 review, round 23, The orchestrator of round 23 (its round-23 common brief, its report and lane archives with their excludes, its re-derivation of round 23's findings, of the open PRs' paths and of #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, and its building of the round-23 pass with any > opening a block quote) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r23_build_common_brief.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Assemble round 23's common brief: the new head and "Since the freeze", then round 22's tail with exact edits.
Run from the juniper-ml worktree root: python3 tmp/phase16-round23/o/r23_build_common_brief.py <root> <launch HH:MM>
"""

import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
LAUNCH = sys.argv[2]
ORCH = ROOT / "tmp/phase16-round23/orch"
R22 = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR22_common_brief.md"
OUT = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR23_common_brief.md"
JUNIPER = str(Path.home()) + "/Development/python/Juniper/"

text = R22.read_text()
tail = text[text.index("## Sources you may read") :]
EDITS = [
    (
        "  working-tree file. `origin/main` was fetched at this round's launch.\n",
        "  working-tree file. `origin/main` held `main`'s head at this round's launch.\n",
    ),
    (
        "- **The turing record's source**",
        "- **pre-commit's cache**, read-only: the cached hooks' sources under `~/.cache/pre-commit/` and, by\n"
        "  `sqlite3 -readonly`, its `db.db`.\n"
        "- **The turing record's source**",
    ),
    (
        "  08:22:46Z, by a script of your own that prints that record's prompt text and nothing else. Of\n"
        "  `5242d4f8-a2f9-4032-ae71-7f7574e06a52.jsonl` (in `…--claude-worktrees-mighty-stirring-acorn/`) and\n"
        "  `916ad374-16e5-4bfe-9f20-2d68681d1e8a.jsonl` (in `…--claude-worktrees-distributed-giggling-clarke/`), read only\n"
        "  their names, sizes and times (`stat`), and of the first each record's `type` and `timestamp` keys.\n",
        "  08:22:46Z, by a script of your own that prints that record's prompt text and nothing else. Of\n"
        "  `23936b77-11f3-43ee-a559-284680447d4e.jsonl` and `4aa6f553-1e7b-4d5d-b740-c45dc2894dd3.jsonl` (both in\n"
        "  `…--claude-worktrees-distributed-giggling-clarke/`), read only their names, sizes and times (`stat`), and of\n"
        "  each its records' `type` and `timestamp` keys; of `tmp/phase16-round22/orch/r22rp_before_banner.md`, its\n"
        "  `stat` too.\n",
    ),
    (
        "- **The primaries' HEAD reflogs**, for O13's sweeps: `.git/logs/HEAD` of each repository directly under\n"
        "  `" + JUNIPER + "`, read as a file by a script that prints only each entry's old and new\n"
        "  sha, its time and its message's first words; for this, run no git in them.\n",
        "- **The primaries' reflogs**, for O13's pulls and the record's fetches: `.git/logs/HEAD` and\n"
        "  `.git/logs/refs/remotes/origin/main` of each repository directly under `" + JUNIPER + "`,\n"
        "  read as files by a script that prints only each entry's old and new sha, its time and its message's first\n"
        "  words; for this, run no git in them.\n",
    ),
    ("tmp/phase16-round22/<your lane>/", "tmp/phase16-round23/<your lane>/"),
]
for old, new in EDITS:
    if tail.count(old) != 1:
        sys.exit(f"edit does not match once: {old[:60]!r} ({tail.count(old)})")
    tail = tail.replace(old, new)
cut, rest = tail.index("## Since the freeze"), tail.index("## Rules")
since = (ORCH / "r23_common_since.md").read_text()
if since.count("@@LAUNCH@@") != 1:
    sys.exit("the launch placeholder does not occur once")
tail = tail[:cut] + since.replace("@@LAUNCH@@", LAUNCH) + tail[rest:]
OUT.write_text((ORCH / "r23_common_head.md").read_text() + "\n" + tail)
print("wrote", OUT, len(OUT.read_text().splitlines()), "lines")
