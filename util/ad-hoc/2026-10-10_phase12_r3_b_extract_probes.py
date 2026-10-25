<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 3 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, tmp.ARbJPNm0rf/bin/extract_probes.py
# Written by Lane 12-R3B (analysis review, adversarial, on round 2's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round3.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Extract round 2's archived probes at 3a929ce9 into the scratch probes/ directory (read-only git show)."""
import subprocess
from pathlib import Path

<<<<<<< HEAD
<<<<<<< HEAD
WT = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
=======
WT = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
WT = str(Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
OUT = Path(__file__).resolve().parent.parent / "probes"
OUT.mkdir(exist_ok=True)
names = subprocess.run(["git", "-C", WT, "ls-tree", "--name-only", "3a929ce9", "util/ad-hoc/"], capture_output=True, text=True, check=True).stdout.split()
n = 0
for name in names:
    if "2026-10-10_phase12_r2_" not in name:
        continue
    text = subprocess.run(["git", "-C", WT, "show", f"3a929ce9:{name}"], capture_output=True, text=True, check=True).stdout
    (OUT / Path(name).name).write_text(text, encoding="utf-8")
    n += 1
print(n, "probes extracted")
