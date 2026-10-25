<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 7 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R7B.YMiD9P/canopy_extract.py
# Written by Lane 12-R7B (analysis review, adversarial, on round 6's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round7.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/unused-import: an import nothing reads is gone),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Lane 12-R7B: extract canopy files from canopy's object store at given revs (read-only; no fetch)."""
import os
import subprocess
<<<<<<< HEAD
<<<<<<< HEAD
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

SCR = os.path.dirname(os.path.abspath(__file__))
os.environ["TMPDIR"] = SCR
CAN = str(Path.home()) + "/Development/python/Juniper/juniper-canopy"
=======

SCR = os.path.dirname(os.path.abspath(__file__))
os.environ["TMPDIR"] = SCR
CAN = "/home/pcalnon/Development/python/Juniper/juniper-canopy"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

SCR = os.path.dirname(os.path.abspath(__file__))
os.environ["TMPDIR"] = SCR
CAN = str(Path.home() / "Development/python/Juniper/juniper-canopy")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
OUT = os.path.join(SCR, "canopy")
os.makedirs(OUT, exist_ok=True)

revs = ["25c5c887", "4f69524b", "v0.8.1"]

# list tree to find paths
r = subprocess.run(["git", "-C", CAN, "ls-tree", "-r", "--name-only", "25c5c887"], capture_output=True, text=True)
paths = r.stdout.split("\n")
want_suffix = [
    "dashboard_manager.py",
    "metrics_panel.py",
    "canopy_constants.py",
    "main.py",
    "USER_MANUAL.md",
    "DEMO_MODE_QUICK_START.md",
    "CHANGELOG.md",
    "ws_dash_bridge.js",
    "websocket_client.js",
]
sel = [p for p in paths if any(p.endswith(s) for s in want_suffix) and "/tests/" not in p]
print("\n".join(sel))
for rev in revs:
    for p in sel:
        rr = subprocess.run(["git", "-C", CAN, "show", f"{rev}:{p}"], capture_output=True)
        if rr.returncode != 0:
            print("MISSING", rev, p)
            continue
        dst = os.path.join(OUT, rev, p)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "wb") as f:
            f.write(rr.stdout)
print("done")
