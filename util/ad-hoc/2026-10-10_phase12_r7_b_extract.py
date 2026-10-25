<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 7 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R7B.YMiD9P/extract.py
# Written by Lane 12-R7B (analysis review, adversarial, on round 6's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round7.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/unused-import: an import nothing reads is gone),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Lane 12-R7B: extract round-6 artifacts from the juniper-ml worktree object store (read-only)."""
import os
import subprocess
<<<<<<< HEAD
<<<<<<< HEAD
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

SCR = os.path.dirname(os.path.abspath(__file__))
os.environ["TMPDIR"] = SCR
WT = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
=======

SCR = os.path.dirname(os.path.abspath(__file__))
os.environ["TMPDIR"] = SCR
WT = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

SCR = os.path.dirname(os.path.abspath(__file__))
os.environ["TMPDIR"] = SCR
WT = str(Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))

FILES = {
    "ledger_r6.md": ("edf8984a", "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"),
    "ledger_r5.md": ("3e755469", "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"),
    "plan.md": ("edf8984a", "notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-FRONTEND-VALIDATION-PLAN.md"),
    "proc.md": ("edf8984a", "notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md"),
    "r6_reports.md": ("edf8984a", "reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round6.md"),
    "pass6.py": ("edf8984a", "util/ad-hoc/2026-10-10_phase12_ledger_round6_corrections.py"),
    "readme_r6.md": ("edf8984a", "reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md"),
    "readme_r5.md": ("3e755469", "reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md"),
    "brief_r6a.md": ("edf8984a", "reports/e2e-canopy-2026-09-02/drafts/lane12R6A_phase12_ledger_brief.md"),
    "brief_r6b.md": ("edf8984a", "reports/e2e-canopy-2026-09-02/drafts/lane12R6B_phase12_ledger_brief.md"),
}

for out, (rev, path) in FILES.items():
    r = subprocess.run(["git", "-C", WT, "show", f"{rev}:{path}"], capture_output=True)
    if r.returncode != 0:
        print("FAIL", out, r.stderr.decode()[:300])
        continue
    with open(os.path.join(SCR, out), "wb") as f:
        f.write(r.stdout)
    print("ok", out, len(r.stdout))

r = subprocess.run(["git", "-C", WT, "diff", "3e755469", "edf8984a"], capture_output=True)
with open(os.path.join(SCR, "diff_r5_r6.patch"), "wb") as f:
    f.write(r.stdout)
print("diff", len(r.stdout))

r = subprocess.run(["git", "-C", WT, "ls-tree", "-r", "--name-only", "edf8984a", "reports/e2e-canopy-2026-09-02/pacer-merged-live/"], capture_output=True)
with open(os.path.join(SCR, "pml_files.txt"), "wb") as f:
    f.write(r.stdout)
print("pml files", r.stdout.count(b"\n"))
