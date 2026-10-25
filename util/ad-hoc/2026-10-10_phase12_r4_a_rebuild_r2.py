<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 4 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R4A.B86lgL/bin/rebuild_r2.py
# Written by Lane 12-R4A (measurement re-creation, on round 3's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round4.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Rebuild round 2's archived probes (--round 2, then --round r2 fixes) in a separate scratch tree and compare."""
import filecmp
import os
import shutil
import subprocess
import sys
from pathlib import Path

S = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad/lane12R4A.B86lgL")
<<<<<<< HEAD
<<<<<<< HEAD
W = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
=======
W = Path("/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke")
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
W = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
RB = S / "rebuild_r2"
AD = RB / "util" / "ad-hoc"
AD.mkdir(parents=True, exist_ok=True)
for f in ("2026-10-10_archive_phase12_lane_probes.py", "2026-10-10_phase12_probes_codeql_fixes.py", "2026-10-05_codeql_python_prescreen.py"):
    shutil.copy2(S / "rebuild/util/ad-hoc" / f, AD / f)
env = dict(os.environ, TMPDIR=str(S), PYTHONDONTWRITEBYTECODE="1")
for args in (["util/ad-hoc/2026-10-10_archive_phase12_lane_probes.py", "--round", "2"], ["util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py", "--round", "r2"]):
    p = subprocess.run([sys.executable, "-B", *args], cwd=RB, capture_output=True, text=True, env=env)
    print(f"$ {' '.join(args)} (exit {p.returncode})\n{p.stdout.strip()[-600:]}\n{p.stderr.strip()[-600:]}")
committed = sorted(W.glob("util/ad-hoc/2026-10-10_phase12_r2_*.py"))
same = [c.name for c in committed if (AD / c.name).exists() and filecmp.cmp(c, AD / c.name, shallow=False)]
print(f"committed {len(committed)}; identical {len(same)}; differ {[c.name for c in committed if c.name not in same]}")
