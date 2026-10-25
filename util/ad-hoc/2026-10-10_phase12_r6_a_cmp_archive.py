<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 6 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R6A.EYWGbA/scripts/cmp_archive.py
# Written by Lane 12-R6A (measurement re-creation, on round 5's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round6.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Lane 12-R6A: compare the rebuilt (and CodeQL-fixed) round-5 probes with 3e755469's archived files, byte for byte,
and the verbatim rebuild with the lanes' sources minus the header."""
import os
import subprocess
from pathlib import Path

S = Path(__file__).resolve().parent.parent
<<<<<<< HEAD
<<<<<<< HEAD
WT = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
=======
WT = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
WT = str(Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
env = dict(os.environ, TMPDIR=str(S))
rebuilt = sorted((S / "rebuild/util/ad-hoc").glob("2026-10-10_phase12_r5_*.py"))
ls = subprocess.run(["git", "-C", WT, "ls-tree", "--name-only", "3e755469", "util/ad-hoc/"], capture_output=True, text=True, env=env).stdout.split()
committed = sorted(p for p in ls if Path(p).name.startswith("2026-10-10_phase12_r5_"))
print("rebuilt", len(rebuilt), "committed", len(committed))
print("names equal:", [p.name for p in rebuilt] == [Path(c).name for c in committed])
for p in rebuilt:
    c = subprocess.run(["git", "-C", WT, "show", f"3e755469:util/ad-hoc/{p.name}"], capture_output=True, env=env).stdout
    print(("IDENTICAL " if c == p.read_bytes() else "DIFFERENT ") + p.name)
