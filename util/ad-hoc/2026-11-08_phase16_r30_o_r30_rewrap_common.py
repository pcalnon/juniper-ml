# Archived 2026-11-08: Phase 16 review, round 30, The orchestrator of round 30 (its report and lane archives with their excludes, the excluded files' byte comparison, its re-derivation of round 30's findings and of which round-29 tools ran, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on with the banner tool's fix, its citation sweep, its short-line check, its building of the round-30 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r30_rewrap_common.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Rewrap round 30's common brief's new list items (its head's and its "Since the freeze"'s) at 118 by the spec
builder's rule, through ``r30_rewrap_item.py``, and the two items of the tail that round 30's builder edits (the canopy
revisions and the transcripts); the rest of the tail, copied from round 29's brief, is left as it was sent. The head's
"What round 29 changed" line is left out, since the item tool would take its sub-bullets into its paragraph, and its
three sub-bullets are rewrapped instead. Run from the juniper-ml worktree root, after the brief is built:
    python3 -B tmp/phase16-round30/o/r30_rewrap_common.py
"""

import subprocess  # nosec B404 - runs the round's own tool with fixed argv
import sys

BRIEF = "reports/e2e-canopy-2026-09-02/drafts/lane16PR30_common_brief.md"
TOOL = "tmp/phase16-round30/o/r30_rewrap_item.py"
PREFIXES = [
    "- **Where it is.** The artifact is the frozen local commit **`63129d40`**",
    "- **Read git objects only.** Use `git show 63129d40:",
    "- **What Phase 16 is.**",
    "- **What rounds 1 to 29 found.**",
    "  - **The pass.** `util/ad-hoc/2026-11-07_phase16_ledger_round29_corrections.py`",
    "  - **Outside the pass:** round 29's 49 archived lane probes",
    "  - Round 29's sources are in this worktree's gitignored `tmp/phase16-round29/`",
    "- **The handoffs this round runs from.** Round 29 ran from",
    "  - `25c5c887` (the merge)",
    "- **The stopping session's notice, and eleven transcripts' times and prompts.**",
    "- **`main` has not moved since the freeze.** juniper-ml `main` is still `303ccc0b`",
    "- **#2360** is at head `0b256139`, OPEN and DIRTY",
    "- **The primaries.** No primary's HEAD or `origin/main` has moved since the freeze",
    "- **Open PRs:** 89 at",
    "- **The owner's questions.** You may not read other sessions' transcripts",
    "- **The transcripts' places.**",
    "- **The round-29 handoffs' files.**",
    "- **This round's session's transcript**, `3e9964c1",
    "- **Merge approval** was granted again on 2026-11-07, in that task prompt.",
]

for prefix in PREFIXES:
    r = subprocess.run([sys.executable, "-B", TOOL, BRIEF, prefix, "118"], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    print(f"{prefix[:50]!r}: {(r.stdout or r.stderr).strip()}")
    if r.returncode:
        sys.exit(1)
