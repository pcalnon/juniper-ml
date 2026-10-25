<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 9 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R9A.qrbWIB/bin/cmp_archive.py
# Written by Lane 12-R9A (measurement re-creation, on round 8's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round9.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Lane 12-R9A: compare the rebuilt (archiver --round 8 + fixer --round r8) probes with the archived ones at a commit.

Reads the archive with ``git show <rev>:util/ad-hoc/<name>`` from the juniper-ml worktree (read-only), lists every
``2026-10-10_phase12_r8_*`` path at that rev, and reports byte equality per file plus any name on one side only.
"""
import subprocess
import sys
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
rev, rebuilt = sys.argv[1], Path(sys.argv[2])
ls = subprocess.run(["git", "-C", WT, "ls-tree", "--name-only", rev, "util/ad-hoc/"], capture_output=True, text=True, check=True).stdout.split()
arch = sorted(Path(p).name for p in ls if Path(p).name.startswith("2026-10-10_phase12_r8_"))
mine = sorted(p.name for p in rebuilt.glob("2026-10-10_phase12_r8_*.py"))
print("archived at", rev, len(arch), "| rebuilt", len(mine))
print("only archived:", sorted(set(arch) - set(mine)), "| only rebuilt:", sorted(set(mine) - set(arch)))
same = 0
for n in sorted(set(arch) & set(mine)):
    a = subprocess.run(["git", "-C", WT, "show", f"{rev}:util/ad-hoc/{n}"], capture_output=True, check=True).stdout
    b = (rebuilt / n).read_bytes()
    ok = a == b
    same += ok
    if not ok:
        print("DIFFERS:", n, len(a), len(b))
print(f"byte-identical: {same} of {len(set(arch) & set(mine))}")
