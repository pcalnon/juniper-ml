<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 5 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R5A.a1GyI5/bin/extract_canopy.py
# Written by Lane 12-R5A (measurement re-creation, on round 4's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round5.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Extract canopy blobs (read-only `git show rev:path`) into the scratch tree: canopy/<rev>/<path>."""
import os
import subprocess
import sys
from pathlib import Path

<<<<<<< HEAD
<<<<<<< HEAD
CANOPY = str(Path.home()) + "/Development/python/Juniper/juniper-canopy"
=======
CANOPY = "/home/pcalnon/Development/python/Juniper/juniper-canopy"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
CANOPY = str(Path.home() / "Development/python/Juniper/juniper-canopy")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
OUT = Path(__file__).resolve().parent.parent / "canopy"
env = dict(os.environ)
env["TMPDIR"] = str(Path(__file__).resolve().parent.parent)
revs = sys.argv[1].split(",")
paths = sys.argv[2:]
for rev in revs:
    for p in paths:
        dst = OUT / rev / p
        dst.parent.mkdir(parents=True, exist_ok=True)
        r = subprocess.run(["git", "-C", CANOPY, "show", f"{rev}:{p}"], capture_output=True, env=env)
        if r.returncode != 0:
            print(f"MISSING {rev}:{p}: {r.stderr.decode().strip()}")
            continue
        dst.write_bytes(r.stdout)
        print(f"ok {rev}:{p} {len(r.stdout)} bytes, {r.stdout.count(b'\n')} lines")
