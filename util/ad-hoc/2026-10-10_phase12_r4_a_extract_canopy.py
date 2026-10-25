<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 4 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R4A.B86lgL/bin/extract_canopy.py
# Written by Lane 12-R4A (measurement re-creation, on round 3's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round4.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Extract canopy files at given revisions (read-only, object store) into <dest>/<rev>/<path>.

usage: python3 -B extract_canopy.py <dest-root> <rev> <path> [<path> ...]
"""
import subprocess
import sys
from pathlib import Path

<<<<<<< HEAD
<<<<<<< HEAD
C = str(Path.home()) + "/Development/python/Juniper/juniper-canopy"
=======
C = "/home/pcalnon/Development/python/Juniper/juniper-canopy"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
C = str(Path.home() / "Development/python/Juniper/juniper-canopy")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))

dest, rev, *paths = sys.argv[1:]
for p in paths:
    r = subprocess.run(["git", "-C", C, "show", f"{rev}:{p}"], capture_output=True)
    if r.returncode != 0:
        print(f"MISSING {rev}:{p}: {r.stderr.decode().strip()}")
        continue
    target = Path(dest) / rev / p
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(r.stdout)
    print(f"{rev}:{p} -> {target} ({len(r.stdout)} bytes, {r.stdout.count(b'\n')} lines)")
