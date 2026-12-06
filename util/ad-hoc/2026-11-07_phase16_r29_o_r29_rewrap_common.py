# Archived 2026-11-07: Phase 16 review, round 29, The orchestrator of round 29 (its report and lane archives with their excludes, the excluded files' byte comparison, its re-derivation of round 29's findings, of the primaries' reflogs and pulls, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its short-line check, its building of the round-29 pass, and its hand archives of round 28's one-off and of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r29_rewrap_common.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Rewrap round 29's common brief's new list items (its head's and its "Since the freeze"'s) at 118 by the spec
builder's rule, through ``r29_rewrap_item.py``; the tail copied from round 28's brief is left as it was sent. The head's
"What round 28 changed" line is left out, since the item tool would take its sub-bullets into its paragraph, and its
three sub-bullets are rewrapped instead. Run from the juniper-ml worktree root, after the brief is built:
    python3 -B tmp/phase16-round29/o/r29_rewrap_common.py
"""

import subprocess  # nosec B404 - runs the round's own tool with fixed argv
import sys

BRIEF = "reports/e2e-canopy-2026-09-02/drafts/lane16PR29_common_brief.md"
TOOL = "tmp/phase16-round29/o/r29_rewrap_item.py"
PREFIXES = [
    "- **Where it is.** The artifact is the frozen local commit **`2c433c1b`**",
    "- **Read git objects only.** Use `git show 2c433c1b:",
    "- **What Phase 16 is.**",
    "- **What rounds 1 to 28 found.**",
    "  - **The pass.** `util/ad-hoc/2026-11-06_phase16_ledger_round28_corrections.py`",
    "  - **Outside the pass:** round 28's 26 archived lane probes",
    "  - Round 28's sources are in this worktree's gitignored `tmp/phase16-round28/`",
    "- **The handoffs this round runs from.** Round 28 ran from",
    "- **`main` has not moved since the freeze.** juniper-ml `main` is still `957f0e94`",
    "- **#2360** is at head `0b256139`, OPEN and DIRTY",
    "- **The primaries.** No primary's HEAD or `origin/main` has moved since the freeze",
    "- **Open PRs:** 81 at 14:01Z",
    "- **The owner's questions.** You may not read other sessions' transcripts; the orchestrator did. A sweep of every\n",
    "- **The send and the acknowledgement.**",
    "- **The round-28 handoff's file.**",
    "- **This round's session's transcript**, `bd3be8de",
    "- **Merge approval** was granted again on 2026-11-06, in that task prompt.",
]

for prefix in PREFIXES:
    prefix = prefix.rstrip("\n")
    r = subprocess.run([sys.executable, "-B", TOOL, BRIEF, prefix, "118"], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    print(f"{prefix[:50]!r}: {(r.stdout or r.stderr).strip()}")
    if r.returncode:
        sys.exit(1)
