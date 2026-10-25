<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 6 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R6A.EYWGbA/scripts/prescreen_changed.py
# Written by Lane 12-R6A (measurement re-creation, on round 5's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round6.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Lane 12-R6A: run the CodeQL prescreen (3e755469's copy) on every .py file `git diff --name-only 2a69b817 3e755469`
lists, each extracted at 3e755469 into this lane's scratch tree with the repo layout."""
import os
import subprocess
import sys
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
OUT = S / "changed_at3e"
names = subprocess.run(["git", "-C", WT, "diff", "--name-only", "2a69b817", "3e755469", "--", "*.py"], capture_output=True, text=True, env=env, check=True).stdout.split()
paths = []
for n in names:
    blob = subprocess.run(["git", "-C", WT, "show", f"3e755469:{n}"], capture_output=True, env=env, check=True).stdout
    p = OUT / n
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(blob)
    paths.append(str(p))
print("files:", len(paths))
r = subprocess.run([sys.executable, "-I", "-B", str(S / "rebuild/util/ad-hoc/2026-10-05_codeql_python_prescreen.py"), *paths], capture_output=True, text=True, env=env)
print("rc", r.returncode)
print(r.stdout[-2000:])
print(r.stderr[-2000:])
