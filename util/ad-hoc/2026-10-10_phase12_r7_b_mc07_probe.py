<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 7 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R7B.YMiD9P/mc07_probe.py
# Written by Lane 12-R7B (analysis review, adversarial, on round 6's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round7.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Lane 12-R7B: was M-CANDIDATES-07's 16 s theme breach (Phase 7) measured on an idle page?"""
import json
import os
import re
import subprocess
<<<<<<< HEAD
<<<<<<< HEAD
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

SCR = os.path.dirname(os.path.abspath(__file__))
os.environ["TMPDIR"] = SCR
WT = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
=======

SCR = os.path.dirname(os.path.abspath(__file__))
os.environ["TMPDIR"] = SCR
WT = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

SCR = os.path.dirname(os.path.abspath(__file__))
os.environ["TMPDIR"] = SCR
WT = str(Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
for fn in ("2026-09-22_m_candidates_07_row_check.json", "2026-09-22_m_candidates_07_theme_diagnosis.json"):
    r = subprocess.run(["git", "-C", WT, "show", f"edf8984a:reports/e2e-canopy-2026-09-02/transcripts/{fn}"], capture_output=True)
    raw = r.stdout.decode("utf-8", "replace")
    print("==", fn, len(raw))
    try:
        d = json.loads(raw)
        if isinstance(d, dict):
            print("  keys:", list(d.keys())[:30])
    except Exception as e:
        print("  not json", e)
    for needle in ("is_running", "running", "phase", "idle", "training", "status"):
        hits = [m.start() for m in re.finditer(re.escape('"' + needle), raw)]
        if hits:
            i = hits[0]
            print(f"  {needle!r} x{len(hits)}: ...{raw[max(0, i - 60): i + 160]!r}")
