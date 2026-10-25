<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 4 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R4A.B86lgL/bin/r3b_copies.py
# Written by Lane 12-R4A (measurement re-creation, on round 3's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round4.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Compare Lane 12-R3B's six bin/ copies with the repo files at 3a929ce9 and 5996ef22 (sha256)."""
import hashlib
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
B = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad/tmp.ARbJPNm0rf/bin")
M = {
    "codeql_fixes.py": "util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py",
    "prescreen.py": "util/ad-hoc/2026-10-05_codeql_python_prescreen.py",
    "release_trace.py": "util/ad-hoc/2026-10-05_f058_census_v2_release_trace.py",
    "deps_diff.py": "util/ad-hoc/2026-10-10_dash_dependencies_diff.py",
    "compare_wiring.py": "util/ad-hoc/2026-10-08_compare_canopy_wiring.py",
    "e2e_finding_triage.py": "util/ad-hoc/e2e_finding_triage.py",
}
h = lambda b: hashlib.sha256(b).hexdigest()[:12]
for name, repo in M.items():
    mine = h((B / name).read_bytes())
    res = []
    for rev in ("3a929ce9", "5996ef22"):
        r = subprocess.run(["git", "show", f"{rev}:{repo}"], cwd=W, capture_output=True)
        res.append(h(r.stdout) if r.returncode == 0 else "absent")
    print(f"{name:22s} lane {mine}  @3a929ce9 {res[0]} {'=' if res[0] == mine else '!='}  @5996ef22 {res[1]} {'=' if res[1] == mine else '!='}")
