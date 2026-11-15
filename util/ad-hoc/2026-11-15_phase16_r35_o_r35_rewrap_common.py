# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_rewrap_common.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Rewrap round 35's common brief's new or edited list items at 118 by the spec builder's rule, through
``r35_rewrap_item.py``: the head's items (but "What round 34 changed", whose sub-bullets are rewrapped instead, since
the item tool would take them into its paragraph), the tail's items that ``r35_build_common_brief.py`` edits or
replaces (this repository's refs, canopy's revisions, the transcripts, GitHub, round 34's sources and this round's
tools, ``origin/main``'s objects) and the Rules' new bullet on forks, and every item of "Since the freeze". The rest
of the tail, copied from round 34's brief, is left as it was sent, and the Rules' scratch-path edit is wrapped by
hand in its block. Written whole by the fork of session 71f42d9f that built round 35's briefs; the copy tool's copy
of round 34's form is kept as ``tmp/phase16-round35/orch/pre_hand/r35_rewrap_common.py.copied.txt``. Run from the
juniper-ml worktree root, after the brief is built:
    python3 -B tmp/phase16-round35/o/r35_rewrap_common.py
"""

import subprocess  # nosec B404 - runs the round's own tool with fixed argv
import sys

BRIEF = "reports/e2e-canopy-2026-09-02/drafts/lane16PR" + "35_common_brief.md"
TOOL = "tmp/phase16-round35/o/r35_rewrap_item.py"
# Rebuilt on 9645cbbc (the first build's form of this tool is kept in tmp/phase16-round35/orch/brief_build1/): the
# artifact's lines name 9645cbbc, "What round 35's pre-launch pass changed" is wrapped by its three sub-bullets (its
# own line is short), and the "Since the freeze" items are the launch2 read's.
PREFIXES = [
    "- **Where it is.** The artifact is the frozen local commit **`9645cbbc`**",
    "- **Read git objects only.** Use `git show 9645cbbc:",
    "- **What Phase 16 is.**",
    "- **What rounds 1 to 34 found.**",
    "  - **The pass.** `util/ad-hoc/2026-11-15_phase16_ledger_round34_corrections.py`",
    "  - **Outside the pass:** round 34's 194 archived lane probes",
    "  - Round 34's sources are in this worktree's gitignored `tmp/phase16-round34/`",
    "  - **Why there is one.** By the owner's standing instruction",
    "  - **The pass.** `util/ad-hoc/2026-11-15_phase16_ledger_round35_prelaunch_corrections.py`",
    "  - **Outside the pass:** nothing tracked.",
    "- **The handoffs and sessions this round runs from.**",
    "- **This repository's refs and reflogs**",
    "  - `25c5c887` (the merge), `4f69524b` (its parent)",
    "- **The stopping session's notice, and thirty-two transcripts' times and prompts.**",
    "- **GitHub, read-only:**",
    "- **Round 34's sources and this round's tools**",
    "- **`origin/main`'s objects**",
    "- **juniper-ml `main`** stood at `11cac1af`",
    "- **The primaries.** No primary's HEAD moved",
    "- **Open PRs:** 35",
    "- **The owner's questions.**",
    "- **The transcripts' places.**",
    "- **This round's session.**",
    "- **Slips the orchestrator and its fork know of**",
    "- **Your forks.**",
]

for prefix in PREFIXES:
    r = subprocess.run([sys.executable, "-B", TOOL, BRIEF, prefix, "118"], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    print(f"{prefix[:50]!r}: {(r.stdout or r.stderr).strip()}")
    if r.returncode:
        sys.exit(1)
