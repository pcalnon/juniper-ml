# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_rewrap_common.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Rewrap round 34's common brief's new list items (its head's and its "Since the freeze"'s) at 118 by the spec
builder's rule, through ``r34_rewrap_item.py``, and the items of the tail that round 34's builder edits or adds (this
repository's refs, canopy's revisions, a sub-bullet, the process table, the transcripts with the writers' versions,
the pre-banner copies and the reads of commands in it, the primaries' reflogs, GitHub, and the relaunch's three new
bullets); the rest of the tail, copied from round 33's brief, is left as it was sent, and the two Rules that the
builder edits are wrapped by hand in its edits. The head's "What round 33 changed" and "What round 34's pre-launch
pass changed" lines are left out, since the item tool would take their sub-bullets into their paragraphs, and their
sub-bullets are rewrapped instead. The relaunch's form, by the fork of session 07e7105d that built the relaunch's
briefs: the first launch's is kept as ``tmp/phase16-round34/orch/pre_hand/r34_rewrap_common.py.launch1.txt`` (round
33's copied form as ``r34_rewrap_common.py.txt`` there). Run from the juniper-ml worktree root, after the brief is
built:
    python3 -B tmp/phase16-round34/o/r34_rewrap_common.py
"""

import subprocess  # nosec B404 - runs the round's own tool with fixed argv
import sys

BRIEF = "reports/e2e-canopy-2026-09-02/drafts/lane16PR34_common_brief.md"
TOOL = "tmp/phase16-round34/o/r34_rewrap_item.py"
PREFIXES = [
    "- **Where it is.** The artifact is the frozen local commit **`1e5ac104`**",
    "- **Read git objects only.** Use `git show 1e5ac104:",
    "- **What Phase 16 is.**",
    "- **What rounds 1 to 33 found.**",
    "  - **The pass.** `util/ad-hoc/2026-11-09_phase16_ledger_round33_corrections.py`",
    "  - **Outside the pass:** round 33's 107 archived lane probes",
    "  - Round 33's sources are in this worktree's gitignored `tmp/phase16-round33/`",
    "  - **What round 34's pre-launch pass has since rewritten.**",
    "  - **Why there is one.**",
    "  - **The pass.** `util/ad-hoc/2026-11-13_phase16_ledger_round34_prelaunch_corrections.py`",
    "  - **Outside the pass:** the relaunch handoff's SUPERSEDED banner",
    "  - The pre-launch pass's sources are in this worktree's gitignored `tmp/phase16-round34/`",
    "- **The handoffs and sessions this round runs from.**",
    "- **This repository's refs and reflogs**",
    "  - `25c5c887` (the merge), `4f69524b` (its parent)",
    "- **The process table, read-only and narrowly:**",
    "- **The stopping session's notice, and twenty-four transcripts' times and prompts.**",
    "- **The primaries' reflogs**",
    "- **GitHub, read-only:**",
    "- **Round 34's pre-launch pass's sources and this round's tools**",
    "- **Round 34's first launch**",
    "- **`origin/main`'s objects**",
    "- **juniper-ml `main`**",
    "- **The primaries.**",
    "- **Open PRs:**",
    "- **The owner's questions.**",
    "- **The transcripts' places.**",
    "- **The round-33 handoff's file.**",
    "- **The relaunch handoff's copies.**",
    "- **This round's session's transcript** holds",
    "- **Merge approval**",
    "- **A second read, at 01:10Z**",
    # The orchestrator's one addition to the fork's Since text, made after the fork's return (its prior form is kept
    # as tmp/phase16-round34/orch/pre_hand/r34_rewrap_common.py.relaunch_fork.txt).
    "- **Two slips in the pre-launch pass's own text that the orchestrator knows of**",
]

for prefix in PREFIXES:
    r = subprocess.run([sys.executable, "-B", TOOL, BRIEF, prefix, "118"], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    print(f"{prefix[:50]!r}: {(r.stdout or r.stderr).strip()}")
    if r.returncode:
        sys.exit(1)
