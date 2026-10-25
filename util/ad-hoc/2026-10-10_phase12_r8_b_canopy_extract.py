<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 8 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R8B.h5n4yT/bin/canopy_extract.py
# Written by Lane 12-R8B (analysis review, adversarial, on round 7's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round8.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Extract canopy files at given revs from the object store (read only, no fetch)."""
import subprocess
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
S = Path(__file__).resolve().parent.parent / "canopy"
FILES = [
    "src/frontend/dashboard_manager.py",
    "src/frontend/components/metrics_panel.py",
    "src/frontend/base_component.py",
    "src/canopy_constants.py",
    "src/settings.py",
    "src/main.py",
    "docs/USER_MANUAL.md",
    "CHANGELOG.md",
    "src/demo_mode.py",
    "src/frontend/assets/ws_dash_bridge.js",
]
for rev in ("25c5c887", "4f69524b"):
    for f in FILES:
        r = subprocess.run(["git", "-C", C, "show", f"{rev}:{f}"], capture_output=True)
        dest = S / rev / f
        dest.parent.mkdir(parents=True, exist_ok=True)
        if r.returncode == 0:
            dest.write_bytes(r.stdout)
            print(rev, f, len(r.stdout.splitlines()))
        else:
            print(rev, f, "MISSING")
