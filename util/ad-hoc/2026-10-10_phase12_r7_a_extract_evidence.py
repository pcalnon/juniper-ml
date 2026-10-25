<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 7 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R7A.5JjGiQ/bin/extract_evidence.py
# Written by Lane 12-R7A (measurement re-creation, on round 6's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round7.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Extract selected evidence files (and older ledger/report versions) from the worktree's object store into scratch."""
import os
import subprocess
<<<<<<< HEAD
<<<<<<< HEAD
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

W = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
=======

W = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

W = str(Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
S = "/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad/lane12R7A.5JjGiQ/ev"
os.makedirs(S, exist_ok=True)
D = "reports/e2e-canopy-2026-09-02/pacer-merged-live/"
want = [
    ("edf8984a", D + "2026-10-10_status_bar_apply_census_merge_25c5c887.json"),
    ("edf8984a", D + "2026-10-10_status_bar_apply_census_parent_4f69524b.json"),
    ("edf8984a", D + "2026-10-10_failure_injection.json"),
    ("edf8984a", D + "2026-10-10_failure_injection_run2_shim.json"),
    ("edf8984a", "reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round5.md"),
    ("edf8984a", "notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-FRONTEND-VALIDATION-PLAN.md"),
    ("3e755469", "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"),
    ("edf8984a", "reports/e2e-canopy-2026-09-02/drafts/lane12R6A_phase12_ledger_brief.md"),
    ("edf8984a", "reports/e2e-canopy-2026-09-02/drafts/lane12R6B_phase12_ledger_brief.md"),
    ("edf8984a", "util/ad-hoc/2026-10-10_archive_phase12_lane_probes.py"),
    ("edf8984a", "util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py"),
    ("3e755469", "util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py"),
    ("3e755469", "util/ad-hoc/2026-10-10_archive_phase12_lane_probes.py"),
    ("edf8984a", "util/ad-hoc/2026-10-05_codeql_python_prescreen.py"),
]
for rev, path in want:
    r = subprocess.run(["git", "-C", W, "show", f"{rev}:{path}"], capture_output=True)
    out = os.path.join(S, rev + "__" + os.path.basename(path))
    if r.returncode:
        print("MISSING", rev, path, r.stderr.decode()[:120].strip())
        continue
    with open(out, "wb") as fh:
        fh.write(r.stdout)
    print(rev, path, len(r.stdout))
