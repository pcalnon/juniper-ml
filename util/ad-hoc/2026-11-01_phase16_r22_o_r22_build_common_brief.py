# Archived 2026-11-01: Phase 16 review, round 22, The orchestrator of round 22 (its round-22 common brief, its report and lane archives with their excludes, its re-derivation of round 22's findings and of #2360's conflicts and the branch's overlap with main, its width gate and compile check, and its building of the round-22 pass with the builder's window-start check, block openers and stop label fixed) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r22_build_common_brief.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# Edited 2026-11-01 by hand for gate G5 (decision D12): line 45's path to the Juniper directory derives from Path.home() (the rewrite tool refuses a path inside a longer string); as archived it read "  `<home>/Development/python/Juniper/`, read as a file by a script that prints only each entry's old and new\n".
"""Assemble round 22's common brief: the new head and "Since the freeze", then round 21's tail with exact edits.
Run from the juniper-ml worktree root: python3 tmp/phase16-round22/o/r22_build_common_brief.py <root> <launch HH:MM>
"""

import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
LAUNCH = sys.argv[2]
ORCH = ROOT / "tmp/phase16-round22/orch"
R21 = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR21_common_brief.md"
OUT = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR22_common_brief.md"

text = R21.read_text()
tail = text[text.index("## Sources you may read") :]
EDITS = [
    (
        "    and `18a49c85` (canopy `main` from 2026-10-29 23:41:18Z, canopy#780, the primary's `origin/main` from\n"
        "    2026-10-30 02:02:50Z and its head from 18:18:34Z), all held locally;\n",
        "    `18a49c85` (canopy `main` from 2026-10-29 23:41:18Z, canopy#780, the primary's `origin/main` from 2026-10-30\n"
        "    02:02:50Z to 19:36:23Z, and its head from 18:18:34Z) and `63fe4b6d` (canopy `main` from 19:36:03Z, canopy#781,\n"
        "    and the primary's `origin/main` from 19:36:23Z), all held locally;\n",
    ),
    (
        "  use `stat`, never `cat`, `cmp`, `md5sum` or a copy, on anything there.\n",
        "  use `stat`, never `cat`, `cmp`, `md5sum` or a copy, on anything there. The demo legs' two copies,\n"
        "  `canopy-805{8,9}.2026-10-10-stdout.log` in the experiment root's `e2e-legs-2026-10-10/`, you may also\n"
        "  `sha256sum`; print no line of either.\n",
    ),
    (
        "  timestamps, and nothing else. Never print, copy or summarise any other part of it.\n",
        "  timestamps, and nothing else. Never print, copy or summarise any other part of it.\n"
        "- **The stopping session's notice, and two transcripts' times.** Of the round-20 session's transcript,\n"
        "  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/eec35eb6-c787-41e9-8d9d-aaa9d6d0d351.jsonl`,\n"
        "  read ONLY its line 77, the `queued_command` record holding the stopping session's notice of 2026-10-30\n"
        "  08:22:46Z, by a script of your own that prints that record's prompt text and nothing else. Of\n"
        "  `5242d4f8-a2f9-4032-ae71-7f7574e06a52.jsonl` (in `…--claude-worktrees-mighty-stirring-acorn/`) and\n"
        "  `916ad374-16e5-4bfe-9f20-2d68681d1e8a.jsonl` (in `…--claude-worktrees-distributed-giggling-clarke/`), read only\n"
        "  their names, sizes and times (`stat`), and of the first each record's `type` and `timestamp` keys.\n"
        "- **The primaries' HEAD reflogs**, for O13's sweeps: `.git/logs/HEAD` of each repository directly under\n"
        "  `" + str(Path.home()) + "/Development/python/Juniper/`, read as a file by a script that prints only each entry's old and new\n"
        "  sha, its time and its message's first words; for this, run no git in them.\n",
    ),
    ("tmp/phase16-round21/<your lane>/", "tmp/phase16-round22/<your lane>/"),
]
for old, new in EDITS:
    if tail.count(old) != 1:
        sys.exit(f"edit does not match once: {old[:60]!r} ({tail.count(old)})")
    tail = tail.replace(old, new)
cut, rest = tail.index("## Since the freeze"), tail.index("## Rules")
since = (ORCH / "r22_common_since.md").read_text()
if since.count("@@LAUNCH@@") != 1:
    sys.exit("the launch placeholder does not occur once")
tail = tail[:cut] + since.replace("@@LAUNCH@@", LAUNCH) + tail[rest:]
OUT.write_text((ORCH / "r22_common_head.md").read_text() + tail)
print("wrote", OUT, len(OUT.read_text().splitlines()), "lines")
