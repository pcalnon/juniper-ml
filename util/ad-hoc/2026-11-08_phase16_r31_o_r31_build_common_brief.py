# Archived 2026-11-08: Phase 16 review, round 31, The orchestrator of round 31 (its report and lane archives with their excludes, the excluded files' byte comparison, the primaries' reflogs and the sessions' activity in the windows of their moves, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 31's findings, its citation sweep by phrase class, its building of the round-31 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r31_build_common_brief.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Assemble round 31's common brief: the new head and "Since the freeze", then round 30's tail with exact edits.
Round 30's ``r30_build_common_brief.py`` with its paths moved to round 31 and its edits replaced by round 31's: the
canopy primary's head at ``63a2f3d7`` since 2026-11-08 08:33:07Z, and canopy ``main``'s ``733b6a3e`` and
``63a2f3d7``; the transcripts round 30's record and banners name, with the two that are now in the primary's project
directory (``3e9964c1``, relocated there at 01:02:19Z, and ``38dad48f``, at 09:09:35Z) and this round's session's, in
the worktree's own project directory since the session moved into the worktree; the copies of the round-29 frozen and
round-30 reports-in handoffs as their writers left them; and the lanes' scratch under ``tmp/phase16-round31/``. Round
30's tail carries its "## Rules" heading on the line its "Since the freeze" ended on; the heading is cut from there
and this round's "Since the freeze" ends with a blank line, so that the heading stands on its own line again. The
open PRs' line is filled from ``orch/r31_open_prs.txt`` at the launch.
Run from the juniper-ml worktree root: python3 -B tmp/phase16-round31/o/r31_build_common_brief.py <root> <launch HH:MM>
"""

import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
LAUNCH = sys.argv[2]
ORCH = ROOT / "tmp/phase16-round31/orch"
R30 = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR30_common_brief.md"
OUT = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR31_common_brief.md"
text = R30.read_text(encoding="utf-8")
tail = text[text.index("## Sources you may read") :]
EDITS = [
    (
        "`af650373` (canopy `main` since 10:48:27Z, canopy#788, the primary's `origin/main`\n"
        "    since 21:03:09Z, and its head since 2026-11-06 13:20:50Z), all held locally;\n",
        "`af650373` (canopy `main` from 10:48:27Z to 2026-11-08 00:58:45Z, canopy#788, the primary's `origin/main`\n"
        "    from 2026-11-04 21:03:09Z to 2026-11-08 00:58:59Z, and its head from 2026-11-06 13:20:50Z to 2026-11-08\n"
        "    08:33:07Z), `733b6a3e` (canopy `main` from 00:58:45Z to 01:21:24Z, canopy#797, and the primary's\n"
        "    `origin/main` from 00:58:59Z to 03:15:33Z) and `63a2f3d7` (canopy `main` since 01:21:24Z, canopy#802, the\n"
        "    primary's `origin/main` since 03:15:33Z, and its head since 08:33:07Z), all held locally;\n",
    ),
    (
        "- **The stopping session's notice, and eleven transcripts' times and prompts.** Of the round-20 session's transcript,\n",
        "- **The stopping session's notice, and thirteen transcripts' times and prompts.** Of the round-20 session's\n  transcript,\n",
    ),
    (
        "  `bd3be8de-efe9-44f3-91c8-e9ec09eb30c5.jsonl` and `7eecef15-b23a-41a8-a4e1-5ad5d270154b.jsonl` (all now in\n"
        "  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/`), and this round's session's,\n"
        "  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/3e9964c1-a32e-46f5-8732-e28fde607664.jsonl`,\n",
        "  `bd3be8de-efe9-44f3-91c8-e9ec09eb30c5.jsonl`, `7eecef15-b23a-41a8-a4e1-5ad5d270154b.jsonl`,\n"
        "  `3e9964c1-a32e-46f5-8732-e28fde607664.jsonl` and `38dad48f-61b8-4f27-9162-96235611cd8d.jsonl` (all now in\n"
        "  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/`), and this round's session's,\n"
        "  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/80aca1e5-01a1-4887-8295-a053da107ff1.jsonl`,\n",
    ),
    (
        "  `tmp/phase16-round28/orch/r28rp_before_banner.md` and `tmp/phase16-round29/orch/r29rp_before_banner.md`, their\n"
        "  `stat` too.\n",
        "  `tmp/phase16-round28/orch/r28rp_before_banner.md`, `tmp/phase16-round29/orch/r29rp_before_banner.md`,\n"
        "  `tmp/phase16-round30/orch/r29f_before_banner.md` and `tmp/phase16-round30/orch/r30rp_before_banner.md`, their\n"
        "  `stat` too.\n",
    ),
    ("tmp/phase16-round" + "30/<your lane>/", "tmp/phase16-round" + "31/<your lane>/"),
]
for old, new in EDITS:
    if tail.count(old) != 1:
        sys.exit(f"edit does not match once: {old[:60]!r} ({tail.count(old)})")
    tail = tail.replace(old, new)
cut, rest = tail.index("## Since the freeze"), tail.index("## Rules")
since = (ORCH / "r31_common_since.md").read_text(encoding="utf-8")
prs = (ORCH / "r31_open_prs.txt").read_text(encoding="utf-8").strip()
for mark, value, times in (("@@LAUNCH@@", LAUNCH, 1), ("@@OPEN_PRS@@", prs, 1)):
    if since.count(mark) != times:
        sys.exit(f"the placeholder {mark} does not occur {times} time(s)")
    since = since.replace(mark, value)
if not since.endswith("\n\n"):
    sys.exit("this round's 'Since the freeze' must end with a blank line")
tail = tail[:cut] + since + tail[rest:]
out = (ORCH / "r31_common_head.md").read_text(encoding="utf-8") + "\n" + tail
if "@@" in out:
    sys.exit("a placeholder is left in the brief")
if out.count("\n## Rules\n") != 1:
    sys.exit("the '## Rules' heading does not stand on its own line once")
OUT.write_text(out, encoding="utf-8")
print("wrote", OUT, len(OUT.read_text(encoding="utf-8").splitlines()), "lines")
