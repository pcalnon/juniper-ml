<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 4 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, /tmp/tmp.ejIeInSlRr/extract.py
# Written by Lane 12-R4B (analysis review, adversarial, on round 3's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round4.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Extract read-only copies of canopy files from its object store into scratch (no fetch, no checkout)."""
import os
import subprocess
import sys
<<<<<<< HEAD
<<<<<<< HEAD
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

CANOPY = str(Path.home()) + "/Development/python/Juniper/juniper-canopy"
=======

CANOPY = "/home/pcalnon/Development/python/Juniper/juniper-canopy"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

CANOPY = str(Path.home() / "Development/python/Juniper/juniper-canopy")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
OUT = "/tmp/tmp.ejIeInSlRr"
REVS = {"c25": "25c5c887", "c4f": "4f69524b", "v081": "v0.8.1", "v080": "v0.8.0", "v070": "v0.7.0"}
PATHS = [
    "src/frontend/dashboard_manager.py",
    "src/frontend/components/metrics_panel.py",
    "src/main.py",
    "src/canopy_constants.py",
    "docs/USER_MANUAL.md",
    "CHANGELOG.md",
]
for tag, rev in REVS.items():
    d = os.path.join(OUT, tag)
    os.makedirs(d, exist_ok=True)
    for p in PATHS:
        r = subprocess.run(["git", "-C", CANOPY, "show", f"{rev}:{p}"], capture_output=True)
        if r.returncode != 0:
            print(tag, p, "MISSING", r.stderr.decode()[:200].strip())
            continue
        fn = os.path.join(d, os.path.basename(p))
        with open(fn, "wb") as fh:
            fh.write(r.stdout)
        print(tag, p, len(r.stdout.splitlines()))
sys.exit(0)
