<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 2 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12r2b.loIQUO/cx.py
# Written by Lane 12-R2B (analysis review, adversarial, on round 1's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round2.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Extract files from canopy's object store: args are rev:path; writes to ex/canopy__<rev>__<path>."""
import subprocess, sys, os
<<<<<<< HEAD
<<<<<<< HEAD
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py
REPO = str(Path.home()) + "/Development/python/Juniper/juniper-canopy"
=======
REPO = "/home/pcalnon/Development/python/Juniper/juniper-canopy"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py
REPO = str(Path.home() / "Development/python/Juniper/juniper-canopy")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
S = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(S, "ex")
os.makedirs(OUT, exist_ok=True)
for arg in sys.argv[1:]:
    rev, path = arg.split(":", 1)
    r = subprocess.run(["git", "-C", REPO, "show", f"{rev}:{path}"], capture_output=True)
    name = "canopy__" + rev.replace("/", "_") + "__" + path.replace("/", "__")
    with open(os.path.join(OUT, name), "wb") as f:
        f.write(r.stdout)
    print(rev, path, len(r.stdout), "bytes", ("ERR " + r.stderr.decode()[:200]) if r.returncode else "", "->", name)
