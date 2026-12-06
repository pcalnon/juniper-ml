# Archived 2026-11-04: Phase 16 review, round 25, The orchestrator of round 25 (its round-25 common brief, its report and lane archives with their excludes, its re-derivation of round 25's findings, of the owner's answers in other sessions, of the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, and its building of the round-25 pass) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r25_build_common_brief.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Assemble round 25's common brief: the new head and "Since the freeze", then round 24's tail with exact edits.
Round 24's ``r24_build_common_brief.py`` with its paths moved to round 25 and its edits replaced by round 25's: canopy
``main``'s ``5c8387c4`` after ``3729b0d6`` among the revisions, and the canopy primary's fetch of 2026-11-03 14:58:16Z;
the transcripts round 24's pass and banners name, with each plain-string prompt's time and whether it carries the merge
approval, a compaction summary told apart; the two round-24 handoffs' copies; and the lanes' scratch under
``tmp/phase16-round25/``. The open PRs' line is filled from ``orch/r25_open_prs.txt`` at the launch.
Run from the juniper-ml worktree root: python3 tmp/phase16-round25/o/r25_build_common_brief.py <root> <launch HH:MM>
"""

import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
LAUNCH = sys.argv[2]
ORCH = ROOT / "tmp/phase16-round25/orch"
R24 = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR24_common_brief.md"
OUT = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR25_common_brief.md"

text = R24.read_text()
tail = text[text.index("## Sources you may read") :]
EDITS = [
    (
        "    02:02:50Z to 19:36:23Z, and its head from 18:18:34Z), `63fe4b6d` (canopy `main` from 19:36:03Z to 2026-11-03\n"
        "    14:48:09Z, canopy#781, and the primary's `origin/main` from 2026-10-30 19:36:23Z) and `3729b0d6` (canopy `main`\n"
        "    since, canopy#787), all held locally;\n",
        "    02:02:50Z to 19:36:23Z, and its head from 18:18:34Z), `63fe4b6d` (canopy `main` from 19:36:03Z to 2026-11-03\n"
        "    14:48:09Z, canopy#781, and the primary's `origin/main` from 2026-10-30 19:36:23Z to 2026-11-03 14:58:16Z) and\n"
        "    `3729b0d6` (canopy `main` from 2026-11-03 14:48:09Z to 23:22:43Z, canopy#787, and the primary's `origin/main`\n"
        "    since 14:58:16Z), all held locally; canopy `main`'s `5c8387c4` (canopy#786, from 2026-11-04 10:07:49Z) and\n"
        "    `af650373` (canopy#788, since 10:48:27Z) are not;\n",
    ),
    (
        "- **The stopping session's notice, and three transcripts' times.** Of the round-20 session's transcript,\n",
        "- **The stopping session's notice, and four transcripts' times and prompts.** Of the round-20 session's transcript,\n",
    ),
    (
        "  08:22:46Z, by a script of your own that prints that record's prompt text and nothing else. Of\n"
        "  `4aa6f553-1e7b-4d5d-b740-c45dc2894dd3.jsonl` (in `…--claude-worktrees-distributed-giggling-clarke/`), and of\n"
        "  `9adbbd54-a80e-40e9-a5ad-6c6099efbf49.jsonl` and `e58a9d38-6e8a-4742-b9f3-160456daa869.jsonl` (both in\n"
        "  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/`), read only their names, sizes and\n"
        "  times (`stat`), and of each its records' `type` and `timestamp` keys; of\n"
        "  `tmp/phase16-round23/orch/r23rp_before_banner.md` and `tmp/phase16-round23/orch/h1103_before_banner.md`, their\n"
        "  `stat` too.\n",
        "  08:22:46Z, by a script of your own that prints that record's prompt text and nothing else. Of\n"
        "  `9adbbd54-a80e-40e9-a5ad-6c6099efbf49.jsonl`, `e58a9d38-6e8a-4742-b9f3-160456daa869.jsonl`,\n"
        "  `df17bdd3-5136-4645-be79-8e92e2e56dd6.jsonl` and `6134092a-8ace-4e77-937f-2f0b23c982ca.jsonl` (all in\n"
        "  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/`), read only their names, sizes and\n"
        "  times (`stat`); of each its records' `type` and `timestamp` keys; and, by a script of your own, for each `user`\n"
        "  record whose message content is a plain string, its line, its `timestamp`, its length, whether its\n"
        "  `isCompactSummary` key is true (a compaction summary, which quotes earlier prompts) and whether the string\n"
        "  contains `merge approval granted`. Print no prompt text. Of `tmp/phase16-round24/orch/r24rp_before_banner.md`\n"
        "  and `tmp/phase16-round25/orch/r24f_before_banner.md`, their `stat` too.\n",
    ),
    ("tmp/phase16-round24/<your lane>/", "tmp/phase16-round25/<your lane>/"),
]
for old, new in EDITS:
    if tail.count(old) != 1:
        sys.exit(f"edit does not match once: {old[:60]!r} ({tail.count(old)})")
    tail = tail.replace(old, new)
cut, rest = tail.index("## Since the freeze"), tail.index("## Rules")
since = (ORCH / "r25_common_since.md").read_text()
prs = (ORCH / "r25_open_prs.txt").read_text().strip()
for mark, value in (("@@LAUNCH@@", LAUNCH), ("@@OPEN_PRS@@", prs)):
    if since.count(mark) != 1:
        sys.exit(f"the placeholder {mark} does not occur once")
    since = since.replace(mark, value)
tail = tail[:cut] + since + tail[rest:]
out = (ORCH / "r25_common_head.md").read_text() + "\n" + tail
if "@@" in out:
    sys.exit("a placeholder is left in the brief")
OUT.write_text(out)
print("wrote", OUT, len(OUT.read_text().splitlines()), "lines")
