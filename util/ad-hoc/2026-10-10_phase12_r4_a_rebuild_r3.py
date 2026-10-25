<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 4 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R4A.B86lgL/bin/rebuild_r3.py
# Written by Lane 12-R4A (measurement re-creation, on round 3's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round4.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Rebuild round 3's archived probes in the scratch tree, prescreen the verbatim copies, apply --round r3, compare.

All writes stay under S (this lane's mktemp -d directory). Reads the worktree's committed r3 probes for comparison.
usage: python3 -B rebuild_r3.py
"""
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
RB = S / "rebuild"
AD = RB / "util" / "ad-hoc"
VERB = S / "verbatim"
env = dict(os.environ, TMPDIR=str(S), PYTHONDONTWRITEBYTECODE="1")


def run(args, cwd):
    p = subprocess.run([sys.executable, "-B", *args], cwd=cwd, capture_output=True, text=True, env=env)
    print(f"$ {' '.join(args)}  (exit {p.returncode})")
    print(p.stdout.rstrip())
    if p.stderr.strip():
        print("STDERR:", p.stderr.rstrip())
    return p.returncode


step = sys.argv[1] if len(sys.argv) > 1 else "all"
if step in ("archive", "all"):
    if any(AD.glob("2026-10-10_phase12_r3_*.py")):
        sys.exit("rebuilt files already present; refusing")
    run(["util/ad-hoc/2026-10-10_archive_phase12_lane_probes.py", "--round", "3"], RB)
    VERB.mkdir(exist_ok=True)
    for f in sorted(AD.glob("2026-10-10_phase12_r3_*.py")):
        shutil.copy2(f, VERB / f.name)
    print("verbatim copies:", len(list(VERB.glob("*.py"))))
if step in ("prescreen", "all"):
    files = sorted(str(f) for f in VERB.glob("*.py"))
    run([str(AD / "2026-10-05_codeql_python_prescreen.py"), *files], S)
if step in ("fix", "all"):
    run(["util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py", "--round", "r3"], RB)
if step in ("compare", "all"):
    same, diff, missing = [], [], []
    committed = sorted(W.glob("util/ad-hoc/2026-10-10_phase12_r3_*.py"))
    for c in committed:
        r = AD / c.name
        if not r.exists():
            missing.append(c.name)
        elif filecmp.cmp(c, r, shallow=False):
            same.append(c.name)
        else:
            diff.append(c.name)
    extra = sorted(set(f.name for f in AD.glob("2026-10-10_phase12_r3_*.py")) - set(c.name for c in committed))
    print(f"committed {len(committed)}; identical {len(same)}; differ {diff}; missing {missing}; extra {extra}")
