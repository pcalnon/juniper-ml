# Archived 2026-11-04: Phase 16 review, round 26, The orchestrator of round 26 (its round-26 common brief and lane launches, its report and lane archives with their excludes, its re-derivation of round 26's findings, of the owner's answers in other sessions, of the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, its building of the round-26 pass, and its hand archive of the gate scripts) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r26_build_common_brief.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Assemble round 26's common brief: the new head and "Since the freeze", then round 25's tail with exact edits.
Round 25's ``r25_build_common_brief.py`` with its paths moved to round 26 and its edits replaced by round 26's: canopy
``main``'s ``5c8387c4`` and ``af650373`` now held locally, the canopy primary's ``origin/main`` having been fetched to
``af650373`` at 2026-11-04 21:03:09Z; the transcripts round 25's pass and banners name, and this round's session's,
with each plain-string prompt's time and whether it carries the merge approval, a compaction summary told apart; the
copies of the two round-25 handoffs and of the round-25 frozen handoff; the four legs' ``JUNIPER_CANOPY_BUILD_DATE``
among the environment variables a lane may read; and the lanes' scratch under ``tmp/phase16-round26/``. The open PRs' line is filled from ``orch/r26_open_prs.txt`` at the launch.
Run from the juniper-ml worktree root: python3 tmp/phase16-round26/o/r26_build_common_brief.py <root> <launch HH:MM>
"""

import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
LAUNCH = sys.argv[2]
ORCH = ROOT / "tmp/phase16-round26/orch"
R25 = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR25_common_brief.md"
OUT = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR26_common_brief.md"

text = R25.read_text()
tail = text[text.index("## Sources you may read") :]
EDITS = [
    (
        "    14:48:09Z, canopy#781, and the primary's `origin/main` from 2026-10-30 19:36:23Z to 2026-11-03 14:58:16Z) and\n"
        "    `3729b0d6` (canopy `main` from 2026-11-03 14:48:09Z to 23:22:43Z, canopy#787, and the primary's `origin/main`\n"
        "    since 14:58:16Z), all held locally; canopy `main`'s `5c8387c4` (canopy#786, from 2026-11-04 10:07:49Z) and\n"
        "    `af650373` (canopy#788, since 10:48:27Z) are not;\n",
        "    14:48:09Z, canopy#781, and the primary's `origin/main` from 2026-10-30 19:36:23Z to 2026-11-03 14:58:16Z),\n"
        "    `3729b0d6` (canopy `main` from 2026-11-03 14:48:09Z to 23:22:43Z, canopy#787, and the primary's `origin/main`\n"
        "    from 14:58:16Z to 2026-11-04 21:03:09Z), `5c8387c4` (canopy `main` from 2026-11-04 10:07:49Z, canopy#786) and\n"
        "    `af650373` (canopy `main` since 10:48:27Z, canopy#788, and the primary's `origin/main` since 21:03:09Z), all\n"
        "    held locally;\n",
    ),
    (
        "- **The stopping session's notice, and four transcripts' times and prompts.** Of the round-20 session's transcript,\n",
        "- **The stopping session's notice, and six transcripts' times and prompts.** Of the round-20 session's transcript,\n",
    ),
    (
        "  `9adbbd54-a80e-40e9-a5ad-6c6099efbf49.jsonl`, `e58a9d38-6e8a-4742-b9f3-160456daa869.jsonl`,\n"
        "  `df17bdd3-5136-4645-be79-8e92e2e56dd6.jsonl` and `6134092a-8ace-4e77-937f-2f0b23c982ca.jsonl` (all in\n",
        "  `9adbbd54-a80e-40e9-a5ad-6c6099efbf49.jsonl`, `e58a9d38-6e8a-4742-b9f3-160456daa869.jsonl`,\n"
        "  `df17bdd3-5136-4645-be79-8e92e2e56dd6.jsonl`, `6134092a-8ace-4e77-937f-2f0b23c982ca.jsonl`,\n"
        "  `efa7ae40-de20-403d-994a-314f60fc42b2.jsonl` and `e057d6d5-4bfd-46d6-a9e7-c2e68b8c08ed.jsonl` (all in\n",
    ),
    (
        "  contains `merge approval granted`. Print no prompt text. Of `tmp/phase16-round24/orch/r24rp_before_banner.md`\n"
        "  and `tmp/phase16-round25/orch/r24f_before_banner.md`, their `stat` too.\n",
        "  contains `merge approval granted`. Print no prompt text. Of `tmp/phase16-round25/orch/r24f_before_banner.md`,\n"
        "  `tmp/phase16-round25/orch/r25rp_before_banner.md` and `tmp/phase16-round26/orch/r25f_before_banner.md`, their\n"
        "  `stat` too.\n",
    ),
    (
        "  four legs only, you may read two variables from `/proc/<pid>/environ`, `JUNIPER_CANOPY_JUNIPER_DATA_URL` and\n"
        "  `JUNIPER_CANOPY_DEMO_MODE`; print no other.\n",
        "  four legs only, you may read three variables from `/proc/<pid>/environ`, `JUNIPER_CANOPY_JUNIPER_DATA_URL`,\n"
        "  `JUNIPER_CANOPY_DEMO_MODE` and `JUNIPER_CANOPY_BUILD_DATE` (the `build_date` that `/v1/health` serves); print\n"
        "  no other.\n",
    ),
    ("tmp/phase16-round25/<your lane>/", "tmp/phase16-round26/<your lane>/"),
]
for old, new in EDITS:
    if tail.count(old) != 1:
        sys.exit(f"edit does not match once: {old[:60]!r} ({tail.count(old)})")
    tail = tail.replace(old, new)
cut, rest = tail.index("## Since the freeze"), tail.index("## Rules")
since = (ORCH / "r26_common_since.md").read_text()
prs = (ORCH / "r26_open_prs.txt").read_text().strip()
for mark, value in (("@@LAUNCH@@", LAUNCH), ("@@OPEN_PRS@@", prs)):
    if since.count(mark) != 1:
        sys.exit(f"the placeholder {mark} does not occur once")
    since = since.replace(mark, value)
tail = tail[:cut] + since + tail[rest:]
out = (ORCH / "r26_common_head.md").read_text() + "\n" + tail
if "@@" in out:
    sys.exit("a placeholder is left in the brief")
OUT.write_text(out)
print("wrote", OUT, len(OUT.read_text().splitlines()), "lines")
