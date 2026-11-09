# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_rewrap_common.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Rewrap round 33's common brief's new list items (its head's and its "Since the freeze"'s) at 118 by the spec
builder's rule, through ``r33_rewrap_item.py``, and the item of the tail that round 33's builder edits (the
transcripts, with the writers' versions, the pre-banner copies and the commands' read in it); the rest of the tail,
copied from round 32's brief, is left as it was sent. The head's "What round 32 changed" line is left out, since the
item tool would take its sub-bullets into its paragraph, and its three sub-bullets are rewrapped instead. Round 32's
tool with its brief, prefixes and their round words moved to round 33, written whole by the session that runs round 33
(its copied form is ``tmp/phase16-round33/orch/pre_hand/r33_rewrap_common.py.txt``). Run from the juniper-ml worktree
root, after the brief is built:
    python3 -B tmp/phase16-round33/o/r33_rewrap_common.py
"""

import subprocess  # nosec B404 - runs the round's own tool with fixed argv
import sys

BRIEF = "reports/e2e-canopy-2026-09-02/drafts/lane16PR33_common_brief.md"
TOOL = "tmp/phase16-round33/o/r33_rewrap_item.py"
PREFIXES = [
    "- **Where it is.** The artifact is the frozen local commit **`36ef1019`**",
    "- **Read git objects only.** Use `git show 36ef1019:",
    "- **What Phase 16 is.**",
    "- **What rounds 1 to 32 found.**",
    "  - **The pass.** `util/ad-hoc/2026-11-09_phase16_ledger_round32_corrections.py`",
    "  - **Outside the pass:** round 32's 77 archived lane probes",
    "  - Round 32's sources are in this worktree's gitignored `tmp/phase16-round32/`",
    "- **The handoffs this round runs from.** Round 32 ran from",
    "- **The stopping session's notice, and seventeen transcripts' times and prompts.**",
    "- **juniper-ml `main` has not moved since the freeze.**",
    "- **#2360** is at head `0b256139`, OPEN and DIRTY",
    "- **The primaries.** No primary's HEAD has moved",
    "- **Open PRs:**",
    "- **The owner's questions.** You may not read other sessions' transcripts",
    "- **The transcripts' places.**",
    "- **The round-32 handoffs' files.**",
    "- **This round's session's transcript** holds",
    "- **Merge approval** was granted again on 2026-11-09, by that task prompt",
]

for prefix in PREFIXES:
    r = subprocess.run([sys.executable, "-B", TOOL, BRIEF, prefix, "118"], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    print(f"{prefix[:50]!r}: {(r.stdout or r.stderr).strip()}")
    if r.returncode:
        sys.exit(1)
