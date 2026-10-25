<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 5 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R5A.a1GyI5/bin/prescreen_changed.py
# Written by Lane 12-R5A (measurement re-creation, on round 4's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round5.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Extract every Python file `git diff --name-only 2a69b817 7942895d` lists, at 7942895d, and prescreen each."""
import os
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
S = Path(__file__).resolve().parent.parent
env = dict(os.environ, TMPDIR=str(S))
names = subprocess.run(["git", "-C", WT, "diff", "--name-only", "2a69b817", "7942895d", "--", "*.py"], capture_output=True, text=True, env=env, check=True).stdout.split()
out = S / "changed_at7942"
out.mkdir(exist_ok=True)
paths = []
for p in names:
    blob = subprocess.run(["git", "-C", WT, "show", f"7942895d:{p}"], capture_output=True, env=env, check=True).stdout
    dst = out / Path(p).name
    dst.write_bytes(blob)
    paths.append(str(dst))
print(f"{len(names)} changed .py files extracted")
r = subprocess.run([sys.executable, "-B", "-I", str(S / "blobs" / "prescreen.py")] + paths, capture_output=True, text=True, env=env)
print("prescreen exit", r.returncode)
print(r.stdout[-3000:], r.stderr[-1000:])
