# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_rewrap_common.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Rewrap round 32's common brief's new list items (its head's and its "Since the freeze"'s) at 118 by the spec
builder's rule, through ``r32_rewrap_item.py``, and the two items of the tail that round 32's builder edits (the
transcripts, and in it the writers' versions); the rest of the tail, copied from round 31's brief, is left as it was
sent. The head's "What round 31 changed" line is left out, since the item tool would take its sub-bullets into its
paragraph, and its three sub-bullets are rewrapped instead. Round 31's tool with its brief, prefixes and their round
words moved to round 32 by hand (its copied form is ``tmp/phase16-round32/orch/pre_hand/r32_rewrap_common.py.txt``);
the canopy revisions' item, which round 32's builder does not edit, is left out. Run from the juniper-ml worktree root,
after the brief is built:
    python3 -B tmp/phase16-round32/o/r32_rewrap_common.py
"""

import subprocess  # nosec B404 - runs the round's own tool with fixed argv
import sys

BRIEF = "reports/e2e-canopy-2026-09-02/drafts/lane16PR32_common_brief.md"
TOOL = "tmp/phase16-round32/o/r32_rewrap_item.py"
PREFIXES = [
    "- **Where it is.** The artifact is the frozen local commit **`1067347f`**",
    "- **Read git objects only.** Use `git show 1067347f:",
    "- **What Phase 16 is.**",
    "- **What rounds 1 to 31 found.**",
    "  - **The pass.** `util/ad-hoc/2026-11-08_phase16_ledger_round31_corrections.py`",
    "  - **Outside the pass:** round 31's 55 archived lane probes",
    "  - Round 31's sources are in this worktree's gitignored `tmp/phase16-round31/`",
    "- **The handoffs this round runs from.** Round 31 ran from",
    "- **The stopping session's notice, and fifteen transcripts' times and prompts.**",
    "- **`main` moved six times since the freeze.**",
    "- **#2360** is at head `0b256139`, OPEN and DIRTY",
    "- **The primaries.** No primary's HEAD has moved",
    "- **Open PRs:**",
    "- **The owner's questions.** You may not read other sessions' transcripts",
    "- **The transcripts' places.**",
    "- **The round-31 handoffs' files.**",
    "- **This round's session's transcript**, `07876821",
    "- **Merge approval** was granted again on 2026-11-08, by that message",
]

for prefix in PREFIXES:
    r = subprocess.run([sys.executable, "-B", TOOL, BRIEF, prefix, "118"], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    print(f"{prefix[:50]!r}: {(r.stdout or r.stderr).strip()}")
    if r.returncode:
        sys.exit(1)
