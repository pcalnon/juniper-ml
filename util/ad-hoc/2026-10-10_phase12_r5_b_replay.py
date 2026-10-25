#!/usr/bin/env python3
<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 5 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R5B.B29F57/replay.py
# Written by Lane 12-R5B (analysis review, adversarial, on round 4's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round5.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Replay round 4's pass on 5996ef22's two files in a scratch tree and compare with 7942895d (read-only on the repo)."""
import hashlib
import os
import subprocess
import sys
<<<<<<< HEAD
<<<<<<< HEAD
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

WT = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
=======

WT = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

WT = str(Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
S = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(S, "replay_tree")
LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
README = "reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md"
PASS = "util/ad-hoc/2026-10-10_phase12_ledger_round4_corrections.py"


def show(rev, path):
    r = subprocess.run(["git", "-C", WT, "show", f"{rev}:{path}"], capture_output=True, check=True)
    return r.stdout


for p in (LEDGER, README):
    d = os.path.join(R, os.path.dirname(p))
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(R, p), "wb") as fh:
        fh.write(show("5996ef22", p))
os.makedirs(os.path.join(R, "util/ad-hoc"), exist_ok=True)
with open(os.path.join(R, PASS), "wb") as fh:
    fh.write(show("7942895d", PASS))

env = dict(os.environ)
env["TMPDIR"] = S
for args in (["--check"], []):
    r = subprocess.run([sys.executable, "-B", PASS] + args, cwd=R, capture_output=True, text=True, env=env)
    print("rc", r.returncode, r.stdout.strip(), r.stderr.strip()[:300])

for p in (LEDGER, README):
    with open(os.path.join(R, p), "rb") as fh:
        got = fh.read()
    want = show("7942895d", p)
    print(p, "IDENTICAL" if got == want else "DIFFERS", hashlib.sha256(got).hexdigest()[:12], hashlib.sha256(want).hexdigest()[:12])
