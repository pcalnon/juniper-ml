# Archived 2026-11-08: Phase 16 review, round 31, The orchestrator of round 31 (its report and lane archives with their excludes, the excluded files' byte comparison, the primaries' reflogs and the sessions' activity in the windows of their moves, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 31's findings, its citation sweep by phrase class, its building of the round-31 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r31_rewrap_common.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Rewrap round 31's common brief's new list items (its head's and its "Since the freeze"'s) at 118 by the spec
builder's rule, through ``r31_rewrap_item.py``, and the two items of the tail that round 31's builder edits (the canopy
revisions and the transcripts); the rest of the tail, copied from round 30's brief, is left as it was sent. The
head's "What round 30 changed" line is left out, since the item tool would take its sub-bullets into its paragraph,
and its three sub-bullets are rewrapped instead. Run from the juniper-ml worktree root, after the brief is built:
    python3 -B tmp/phase16-round31/o/r31_rewrap_common.py
"""

import subprocess  # nosec B404 - runs the round's own tool with fixed argv
import sys

BRIEF = "reports/e2e-canopy-2026-09-02/drafts/lane16PR31_common_brief.md"
TOOL = "tmp/phase16-round31/o/r31_rewrap_item.py"
PREFIXES = [
    "- **Where it is.** The artifact is the frozen local commit **`36f40700`**",
    "- **Read git objects only.** Use `git show 36f40700:",
    "- **What Phase 16 is.**",
    "- **What rounds 1 to 30 found.**",
    "  - **The pass.** `util/ad-hoc/2026-11-08_phase16_ledger_round30_corrections.py`",
    "  - **Outside the pass:** round 30's 37 archived lane probes",
    "  - Round 30's sources are in this worktree's gitignored `tmp/phase16-round30/`",
    "- **The handoffs this round runs from.** Round 30 ran from",
    "  - `25c5c887` (the merge)",
    "- **The stopping session's notice, and thirteen transcripts' times and prompts.**",
    "- **`main` moved twice since the freeze.**",
    "- **#2360** is at head `0b256139`, OPEN and DIRTY",
    "- **The primaries.** From 2026-11-08 08:30:54Z",
    "- **Open PRs:**",
    "- **The owner's questions.** You may not read other sessions' transcripts",
    "- **The transcripts' places.**",
    "- **The round-30 handoffs' files.**",
    "- **This round's session's transcript**, `80aca1e5",
    "- **Merge approval** was granted again on 2026-11-08, in that task prompt.",
]

for prefix in PREFIXES:
    r = subprocess.run([sys.executable, "-B", TOOL, BRIEF, prefix, "118"], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    print(f"{prefix[:50]!r}: {(r.stdout or r.stderr).strip()}")
    if r.returncode:
        sys.exit(1)
