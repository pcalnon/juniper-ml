<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 7 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R7A.5JjGiQ/bin/cmp_archived.py
# Written by Lane 12-R7A (measurement re-creation, on round 6's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round7.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Extract util/ad-hoc/2026-10-10_phase12_r6_*.py at edf8984a and compare byte-for-byte with the scratch rebuild.

Also checks the rebuilt verbatim bodies against the lanes' originals (after the archiver header block).
"""
import hashlib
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
S = "/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad/lane12R7A.5JjGiQ"
REB = S + "/rebuild/util/ad-hoc"
VERB = S + "/rebuild_verbatim"
OUT = S + "/archived_edf"
ls = subprocess.run(["git", "-C", W, "ls-tree", "--name-only", "edf8984a", "util/ad-hoc/"], capture_output=True, text=True, check=True).stdout.split()
names = sorted(os.path.basename(p) for p in ls if os.path.basename(p).startswith("2026-10-10_phase12_r6_"))
print("archived r6 files at edf8984a:", len(names))
in3e = subprocess.run(["git", "-C", W, "ls-tree", "--name-only", "3e755469", "util/ad-hoc/"], capture_output=True, text=True, check=True).stdout.split()
print("r6 files already at 3e755469:", sum(1 for p in in3e if os.path.basename(p).startswith("2026-10-10_phase12_r6_")))
same = 0
for n in names:
    data = subprocess.run(["git", "-C", W, "show", f"edf8984a:util/ad-hoc/{n}"], capture_output=True, check=True).stdout
    with open(os.path.join(OUT, n), "wb") as fh:
        fh.write(data)
    with open(os.path.join(REB, n), "rb") as fh:
        mine = fh.read()
    eq = mine == data
    same += eq
    print(f"{'SAME' if eq else 'DIFF'} {n} {len(data)} {hashlib.sha256(data).hexdigest()[:12]}")
print(f"{same} of {len(names)} byte-identical to the scratch rebuild (archiver --round 6, then fixer --round r6)")
rebuilt = sorted(f for f in os.listdir(REB) if f.startswith("2026-10-10_phase12_r6_"))
print("rebuilt but not archived:", sorted(set(rebuilt) - set(names)), "archived but not rebuilt:", sorted(set(names) - set(rebuilt)))
