<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 7 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R7A.5JjGiQ/bin/canopy_blobs.py
# Written by Lane 12-R7A (measurement re-creation, on round 6's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round7.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Are the lanes' canopy-file copies blobs in canopy's object store? Do R6A's verbatim_r5 files carry the archiver header?"""
import hashlib
import os
import subprocess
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
SP = "/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad/"
fs = [SP + "lane12R6A.EYWGbA/canopy/" + x for x in ("m/canopy_constants.py", "m/dashboard_manager.py", "m/main.py", "m/metrics_panel.py", "p/dashboard_manager.py")]
fs += [SP + "lane12R6B.kagHIq/canopy/" + x for x in sorted(os.listdir(SP + "lane12R6B.kagHIq/canopy")) if x.endswith(".py")]
for f in fs:
    with open(f, "rb") as fh:
        d = fh.read()
    s = hashlib.sha1(b"blob %d\0" % len(d) + d).hexdigest()
    r = subprocess.run(["git", "-C", C, "cat-file", "-e", s])
    print("CANOPY-BLOB" if r.returncode == 0 else "NOT", f.split("scratchpad/")[1])
v = SP + "lane12R6A.EYWGbA/verbatim_r5/"
marker = "# Everything below this block is the lane's file, unmodified."
n = 0
for x in sorted(os.listdir(v)):
    with open(v + x, encoding="utf-8") as fh:
        n += fh.read().count(marker) == 1
print(n, "of", len(os.listdir(v)), "verbatim_r5 files carry the archiver's ARCHIVED VERBATIM header")
