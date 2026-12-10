# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_rewrap_common.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Rewrap round 36's common brief's new or edited list items at 118 by the spec builder's rule, through
``r36_rewrap_item.py``: the head's items (but "What round 35 changed" and "What round 36's pre-launch pass changed",
whose sub-bullets are rewrapped instead, since the item tool would take them into its paragraph), the tail's items
that ``r36_build_common_brief.py`` edits, replaces or inserts (this repository's refs, canopy's revisions, the
transcripts, round 35's second session's and this round's transcripts, GitHub, round 35's sources and this round's
tools, ``origin/main``'s objects), and every item of "Since the freeze". The rest of the tail, copied from round 35's
brief, is left as it was sent; the Rules' scratch-path edit changes one digit in place. Round 35's tool (written
whole by the fork of session 71f42d9f that built round 35's briefs), its brief and its prefixes moved one round on by
the fork of session 6d72d0f4 that built round 36's; its copied form is
``tmp/phase16-round36/orch/pre_hand/r36_rewrap_common.py.copied.txt``. Run from the juniper-ml worktree root, after
the brief is built:
    python3 -B tmp/phase16-round36/o/r36_rewrap_common.py
"""

import subprocess  # nosec B404 - runs the round's own tool with fixed argv
import sys

BRIEF = "reports/e2e-canopy-2026-09-02/drafts/lane16PR" + "36_common_brief.md"
TOOL = "tmp/phase16-round36/o/r36_rewrap_item.py"
PREFIXES = [
    "- **Where it is.** The artifact is the frozen local commit **`b35c3e5e`**",
    "- **Read git objects only.** Use `git show b35c3e5e:",
    "- **What Phase 16 is.**",
    "- **What rounds 1 to 35 found.**",
    "  - **The pass.** `util/ad-hoc/2026-11-15_phase16_ledger_round35_corrections.py`",
    "  - **Outside the pass:** round 35's 100 archived lane probes",
    "  - Round 35's sources are in this worktree's gitignored `tmp/phase16-round35/`",
    "  - **Why there is one.** By the owner's standing instruction",
    "  - **The pass.** `util/ad-hoc/2026-11-15_phase16_ledger_round36_prelaunch_corrections.py`",
    "  - **Outside the pass:** nothing tracked.",
    "- **The handoffs and sessions this round runs from.**",
    "- **This repository's refs and reflogs**",
    "  - `25c5c887` (the merge), `4f69524b` (its parent)",
    "- **The stopping session's notice, and thirty-two transcripts' times and prompts.**",
    "- **Round 35's second session, its forks and lanes, and this round's transcripts.**",
    "- **GitHub, read-only:**",
    "- **Round 35's sources and this round's tools**",
    "- **`origin/main`'s objects**",
    "- **juniper-ml `main`** stood at `edea2eb1`",
    "- **The primaries.** No primary's HEAD moved",
    "- **Open PRs:** 3",
    "- **The owner's questions.**",
    "- **The transcripts' places.**",
    "- **This round's session.**",
    "- **Slips the orchestrator and its fork know of**",
]

for prefix in PREFIXES:
    r = subprocess.run([sys.executable, "-B", TOOL, BRIEF, prefix, "118"], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    print(f"{prefix[:50]!r}: {(r.stdout or r.stderr).strip()}")
    if r.returncode:
        sys.exit(1)
