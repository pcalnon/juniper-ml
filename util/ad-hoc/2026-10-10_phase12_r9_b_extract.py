<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 9 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R9B.Bc7AbP/bin/extract.py
# Written by Lane 12-R9B (analysis review, adversarial, on round 8's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round9.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Extract files at given commits from the juniper-ml worktree into the lane scratch dir (read only)."""
import os
import subprocess
import sys
<<<<<<< HEAD
<<<<<<< HEAD
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

WT = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
=======

WT = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

WT = str(Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

L = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
R = "reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md"
PR = "reports/e2e-canopy-2026-09-02/drafts/phase12_pr_body_draft.md"
PLAN = "notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-FRONTEND-VALIDATION-PLAN.md"
PASS = "util/ad-hoc/2026-10-10_phase12_ledger_round8_corrections.py"
HO = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-10_canopy-phase12-round8-next.md"


def run(args, out=None):
    r = subprocess.run(["git", "-C", WT] + args, capture_output=True)
    if r.returncode != 0:
        sys.stderr.write("FAIL %s: %s\n" % (args, r.stderr.decode()[:300]))
        return None
    if out:
        with open(os.path.join(S, out), "wb") as f:
            f.write(r.stdout)
        print("wrote", out, len(r.stdout))
    return r.stdout


for rev, tag in (("2c7fdd57", "8"), ("2df398ec", "7")):
    run(["show", "%s:%s" % (rev, L)], "L%s.md" % tag)
    run(["show", "%s:%s" % (rev, R)], "R%s.md" % tag)
    run(["show", "%s:%s" % (rev, PR)], "PR%s.md" % tag)
run(["show", "2c7fdd57:%s" % PLAN], "PLAN.md")
run(["show", "2c7fdd57:%s" % PASS], "pass8.py")
run(["diff", "2df398ec", "2c7fdd57", "--", L], "ledger.diff")
run(["diff", "2df398ec", "2c7fdd57", "--", R], "readme.diff")
run(["diff", "2df398ec", "2c7fdd57", "--", PR], "prbody.diff")
names = run(["diff", "--name-only", "2df398ec", "2c7fdd57"])
print(names.decode() if names else "")
