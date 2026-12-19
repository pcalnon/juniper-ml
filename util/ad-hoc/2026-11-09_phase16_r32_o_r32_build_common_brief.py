# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_build_common_brief.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Assemble round 32's common brief: the new head and "Since the freeze", then round 31's tail with exact edits.
Written fresh for round 32 (r31rp's trap: a copy of round 31's builder carries round 31's edits, whose NEW text the
copy tool moves to round 32). The edits: the transcripts round 31's record and banners name, with the two that are
now in the primary's project directory (``80aca1e5``, relocated there at 14:45:52Z, and ``4f56e8ee``, last written
there at 23:33:48Z) and this round's session's, in the worktree's own project directory since the session moved into
the worktree; the two writers' versions of r30f and r31rp that the orchestrator rebuilt from their writers'
transcripts, which round 31 did not keep; and the lanes' scratch under ``tmp/phase16-round32/``. Round 31's tail
carries its "## Since the freeze" section between "## Sources you may read" and "## Rules"; this round's replaces it.
The placeholders ``@@LAUNCH@@`` (once), ``@@OPEN_PRS@@`` (once) and ``@@SFX@@`` (the suffix of the facts re-read the
brief cites, six times) are filled at the launch, the open PRs' line from ``orch/r32_open_prs.txt``.
Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round32/o/r32_build_common_brief.py <root> "<HH:MMZ on YYYY-MM-DD>" <facts suffix>
"""

import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
LAUNCH = sys.argv[2]
SFX = sys.argv[3]
ORCH = ROOT / "tmp/phase16-round32/orch"
R31 = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR31_common_brief.md"
OUT = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR32_common_brief.md"
text = R31.read_text(encoding="utf-8")
tail = text[text.index("## Sources you may read") :]
EDITS = [
    (
        "- **The stopping session's notice, and thirteen transcripts' times and prompts.** Of the round-20 session's\n",
        "- **The stopping session's notice, and fifteen transcripts' times and prompts.** Of the round-20 session's\n",
    ),
    (
        "  `3e9964c1-a32e-46f5-8732-e28fde607664.jsonl` and `38dad48f-61b8-4f27-9162-96235611cd8d.jsonl` (all now in\n"
        "  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/`), and this round's session's,\n"
        "  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/80aca1e5-01a1-4887-8295-a053da107ff1.jsonl`,\n",
        "  `3e9964c1-a32e-46f5-8732-e28fde607664.jsonl`, `38dad48f-61b8-4f27-9162-96235611cd8d.jsonl`,\n"
        "  `80aca1e5-01a1-4887-8295-a053da107ff1.jsonl` and `4f56e8ee-e610-42c5-a025-e22198059e08.jsonl` (all now in\n"
        "  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/`), and this round's session's,\n"
        "  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/07876821-8668-4d69-8aaa-444ffd082500.jsonl`,\n",
    ),
    (
        "  `tmp/phase16-round30/orch/r29f_before_banner.md` and `tmp/phase16-round30/orch/r30rp_before_banner.md`, their `stat`\n"
        "  too.\n",
        "  `tmp/phase16-round30/orch/r29f_before_banner.md` and `tmp/phase16-round30/orch/r30rp_before_banner.md`, their `stat`\n"
        "  too; and the two writers' versions the orchestrator rebuilt for this round, `tmp/phase16-round32/orch/r30f_writer_version.md`\n"
        "  and `tmp/phase16-round32/orch/r31rp_writer_version.md`, in full (\"Since the freeze\").\n",
    ),
    ("tmp/phase16-round" + "31/<your lane>/", "tmp/phase16-round" + "32/<your lane>/"),
]
for old, new in EDITS:
    if tail.count(old) != 1:
        sys.exit(f"edit does not match once: {old[:60]!r} ({tail.count(old)})")
    tail = tail.replace(old, new)
cut, rest = tail.index("## Since the freeze"), tail.index("## Rules")
since = (ORCH / "r32_common_since.md").read_text(encoding="utf-8")
prs = (ORCH / "r32_open_prs.txt").read_text(encoding="utf-8").strip()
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
out = (ORCH / "r32_common_head.md").read_text(encoding="utf-8") + "\n" + tail
if "@@" in out:
    sys.exit("a placeholder is left in the brief")
if out.count("\n## Rules\n") != 1:
    sys.exit("the '## Rules' heading does not stand on its own line once")
if OUT.exists():
    sys.exit(f"refusing to overwrite {OUT}")
OUT.write_text(out, encoding="utf-8")
print("wrote", OUT, len(OUT.read_text(encoding="utf-8").splitlines()), "lines")
