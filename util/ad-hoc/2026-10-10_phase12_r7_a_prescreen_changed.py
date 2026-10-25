<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 7 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R7A.5JjGiQ/bin/prescreen_changed.py
# Written by Lane 12-R7A (measurement re-creation, on round 6's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round7.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Prescreen every Python file `git diff --name-only 2a69b817 edf8984a` lists, as it stands at edf8984a.

Each file is extracted (repo layout kept) into scratch and handed to the prescreen copied from edf8984a.
"""
import os
import subprocess
import sys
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
OUT = S + "/changed_at_edf"
PRE = S + "/rebuild/util/ad-hoc/2026-10-05_codeql_python_prescreen.py"
names = subprocess.run(["git", "-C", W, "diff", "--name-only", "2a69b817", "edf8984a"], capture_output=True, text=True, check=True).stdout.split()
py = [n for n in names if n.endswith(".py")]
paths = []
for n in py:
    r = subprocess.run(["git", "-C", W, "show", f"edf8984a:{n}"], capture_output=True)
    if r.returncode:
        print("not at edf8984a (deleted):", n)
        continue
    p = os.path.join(OUT, n)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as fh:
        fh.write(r.stdout)
    paths.append(p)
print(f"{len(names)} changed paths, {len(py)} .py, {len(paths)} extracted")
r = subprocess.run([sys.executable, "-B", PRE] + paths, capture_output=True, text=True, cwd=OUT)
print(r.stdout.replace(OUT + "/", "")[-3000:])
print("rc", r.returncode, r.stderr[-500:])
n6 = [p for p in paths if "_phase12_r6_" in p]
print("r6 probes among them:", len(n6))
