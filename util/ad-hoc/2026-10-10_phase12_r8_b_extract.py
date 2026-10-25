<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 8 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R8B.h5n4yT/bin/extract.py
# Written by Lane 12-R8B (analysis review, adversarial, on round 7's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round8.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/unused-import: an import nothing reads is gone),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Extract files at given revs from the worktree's object store into the scratch dir (read only)."""
import subprocess
from pathlib import Path

<<<<<<< HEAD
<<<<<<< HEAD
W = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
=======
W = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
W = str(Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
S = Path(__file__).resolve().parent.parent

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
README = "reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md"
PLAN = "notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-FRONTEND-VALIDATION-PLAN.md"


def show(rev, path):
    return subprocess.run(["git", "-C", W, "show", f"{rev}:{path}"], check=True, capture_output=True).stdout


def put(dest, data):
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)


for rev, sub in (("edf8984a", "orig"), ("2df398ec", "after")):
    for p in (LEDGER, README):
        put(S / sub / p, show(rev, p))
put(S / "plan.md", show("2df398ec", PLAN))
for sub in ("orig", "after"):
    for p in (LEDGER, README):
        f = S / sub / p
        print(sub, p, f.stat().st_size)
