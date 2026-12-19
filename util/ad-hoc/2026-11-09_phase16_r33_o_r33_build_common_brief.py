# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_build_common_brief.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Assemble round 33's common brief: the new head and "Since the freeze", then round 32's tail with exact edits.
Written fresh for round 33 by the session that wrote round 32's pass and runs round 33 (6290230e), over its copy of
round 32's builder (the copied form is ``tmp/phase16-round33/orch/pre_hand/r33_build_common_brief.py.txt``). The edits:
the transcripts round 32's record and banners name, with round 32's launch session's now in the primary's project
directory (``07876821``, moved there at 2026-11-09 09:17:57Z) and this round's session's, with its fork's, in the
worktree's own project directory, so seventeen; a narrow read of the ``tool_use`` commands at the lines of session
``4f56e8ee``'s transcript and its fork's that round 32's record cites for its settled run classes; the two pre-banner
copies round 32 kept beside the two writers' versions round 32's orchestrator rebuilt; and the lanes' scratch under
``tmp/phase16-round33/``. Round 32's tail carries its "## Since the freeze" section between "## Sources you may
read" and "## Rules"; this round's replaces it. The placeholders ``@@LAUNCH@@`` (once), ``@@OPEN_PRS@@`` (once) and
``@@SFX@@`` (the suffix of the facts re-read the brief cites, six times) are filled at the launch, the open PRs' line
from ``orch/r33_open_prs.txt``. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round33/o/r33_build_common_brief.py <root> "<HH:MMZ on YYYY-MM-DD>" <facts suffix>
"""

import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
LAUNCH = sys.argv[2]
SFX = sys.argv[3]
ORCH = ROOT / "tmp/phase16-round33/orch"
R32 = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR32_common_brief.md"
OUT = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR33_common_brief.md"
text = R32.read_text(encoding="utf-8")
tail = text[text.index("## Sources you may read") :]
EDITS = [
    (
        "- **The stopping session's notice, and fifteen transcripts' times and prompts.** Of the round-20 session's transcript,\n",
        "- **The stopping session's notice, and seventeen transcripts' times and prompts.** Of the round-20 session's transcript,\n",
    ),
    (
        "  `80aca1e5-01a1-4887-8295-a053da107ff1.jsonl` and `4f56e8ee-e610-42c5-a025-e22198059e08.jsonl` (all now in\n"
        "  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/`), and this round's session's,\n"
        "  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/07876821-8668-4d69-8aaa-444ffd082500.jsonl`,\n",
        "  `80aca1e5-01a1-4887-8295-a053da107ff1.jsonl`, `4f56e8ee-e610-42c5-a025-e22198059e08.jsonl` and\n"
        "  `07876821-8668-4d69-8aaa-444ffd082500.jsonl` (all now in\n"
        "  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/`), and this round's session's,\n"
        "  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/6290230e-773d-4556-9e85-5789e2958b57.jsonl`,\n"
        "  with its fork's, `…/6290230e-773d-4556-9e85-5789e2958b57/subagents/agent-a17fe384ca4538082.jsonl`,\n",
    ),
    (
        "  too; and the two writers' versions the orchestrator rebuilt for this round,\n"
        "  `tmp/phase16-round32/orch/r30f_writer_version.md` and `tmp/phase16-round32/orch/r31rp_writer_version.md`, in full\n"
        "  (\"Since the freeze\").\n",
        "  too; and, in full, the two writers' versions round 32's orchestrator rebuilt,\n"
        "  `tmp/phase16-round32/orch/r30f_writer_version.md` and `tmp/phase16-round32/orch/r31rp_writer_version.md`, and the\n"
        "  two pre-banner copies round 32 kept, `tmp/phase16-round32/orch/r31f_before_banner.md` and\n"
        "  `tmp/phase16-round32/orch/r32rp_before_banner.md` (\"Since the freeze\"). Of session `4f56e8ee`'s transcript and its\n"
        "  fork's, `…/4f56e8ee-e610-42c5-a025-e22198059e08/subagents/agent-adccee59442f947f3.jsonl`, you may also print, by a\n"
        "  script of your own, the `name` and the `command` input of each `tool_use` part at the lines round 32's record and\n"
        "  the archive record's Round 31 section cite for the run classes (525, 988, 1249, 1340, 1453, 1690, 1712, 1786 and\n"
        "  1803 of the first; 153, 375, 403 and 411 of the fork's), and nothing else.\n",
    ),
    ("tmp/phase16-round" + "32/<your lane>/", "tmp/phase16-round" + "33/<your lane>/"),
]
for old, new in EDITS:
    if tail.count(old) != 1:
        sys.exit(f"edit does not match once: {old[:60]!r} ({tail.count(old)})")
    tail = tail.replace(old, new)
cut, rest = tail.index("## Since the freeze"), tail.index("## Rules")
since = (ORCH / "r33_common_since.md").read_text(encoding="utf-8")
prs = (ORCH / "r33_open_prs.txt").read_text(encoding="utf-8").strip()
for mark, value, times in (("@@LAUNCH@@", LAUNCH, 1), ("@@OPEN_PRS@@", prs, 1)):
    if since.count(mark) != times:
        sys.exit(f"the placeholder {mark} does not occur {times} time(s)")
    since = since.replace(mark, value)
if since.count("@@SFX@@") != 6:
    sys.exit(f"the placeholder @@SFX@@ occurs {since.count('@@SFX@@')} times, not 6")
since = since.replace("@@SFX@@", SFX)
if not since.endswith("\n\n"):
    sys.exit("this round's 'Since the freeze' must end with a blank line")
tail = tail[:cut] + since + tail[rest:]
out = (ORCH / "r33_common_head.md").read_text(encoding="utf-8") + "\n" + tail
if "@@" in out:
    sys.exit("a placeholder is left in the brief")
if out.count("\n## Rules\n") != 1:
    sys.exit("the '## Rules' heading does not stand on its own line once")
if OUT.exists():
    sys.exit(f"refusing to overwrite {OUT}")
OUT.write_text(out, encoding="utf-8")
print("wrote", OUT, len(OUT.read_text(encoding="utf-8").splitlines()), "lines")
