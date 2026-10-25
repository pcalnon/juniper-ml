#!/usr/bin/env python3
<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 6 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R6B.kagHIq/cgrep.py
# Written by Lane 12-R6B (analysis review, adversarial, on round 5's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round6.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Read-only git grep / ls-tree / show over canopy's object store (no fetch, no checkout).

Usage:
  cgrep.py grep <rev> <pattern> [pathspec ...]     (case-insensitive, extended regex)
  cgrep.py ls <rev> [pathspec ...]
  cgrep.py show <rev> <path> <outfile>
  cgrep.py revparse <rev>
"""
import subprocess
import sys
<<<<<<< HEAD
<<<<<<< HEAD
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

C = str(Path.home()) + "/Development/python/Juniper/juniper-canopy"
=======

C = "/home/pcalnon/Development/python/Juniper/juniper-canopy"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

C = str(Path.home() / "Development/python/Juniper/juniper-canopy")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
cmd = sys.argv[1]
if cmd == "grep":
    rev, pat = sys.argv[2], sys.argv[3]
    spec = sys.argv[4:]
    args = ["git", "-C", C, "grep", "-n", "-i", "-E", pat, rev]
    if spec:
        args += ["--"] + spec
    r = subprocess.run(args, capture_output=True, text=True)
    sys.stdout.write(r.stdout)
    if r.returncode not in (0, 1):
        sys.stderr.write(r.stderr)
    print(f"[exit {r.returncode}; {len(r.stdout.splitlines())} lines]")
elif cmd == "ls":
    rev = sys.argv[2]
    spec = sys.argv[3:]
    args = ["git", "-C", C, "ls-tree", "-r", "--name-only", rev]
    if spec:
        args += ["--"] + spec
    r = subprocess.run(args, capture_output=True, text=True)
    sys.stdout.write(r.stdout)
    sys.stderr.write(r.stderr)
elif cmd == "show":
    rev, path, out = sys.argv[2], sys.argv[3], sys.argv[4]
    r = subprocess.run(["git", "-C", C, "show", f"{rev}:{path}"], capture_output=True)
    if r.returncode != 0:
        print("FAIL", r.stderr.decode(errors="replace"))
    else:
        with open(out, "wb") as fh:
            fh.write(r.stdout)
        print("OK", out, len(r.stdout))
elif cmd == "revparse":
    r = subprocess.run(["git", "-C", C, "rev-parse", "--verify", sys.argv[2] + "^{commit}"], capture_output=True, text=True)
    print(r.stdout.strip(), r.stderr.strip())
