<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 9 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R9B.Bc7AbP/bin/phase9.py
# Written by Lane 12-R9B (analysis review, adversarial, on round 8's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round9.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Read Phase 9's demo drive transcript (git blob) and print each leg's served sha, verdicts, and the deny arm's samples."""
import json
import os
import subprocess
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
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = "reports/e2e-canopy-2026-09-02/transcripts/2026-09-23_f055_f025_allow_arm_demo_drive.json"
raw = subprocess.run(["git", "-C", WT, "show", "2c7fdd57:" + P], capture_output=True, check=True).stdout
with open(os.path.join(S, "phase9_drive.json"), "wb") as fh:
    fh.write(raw)
d = json.loads(raw)
print("top keys", list(d.keys()))
print("args", d.get("args"))
for leg in d.get("legs", []):
    print("== leg", leg.get("label"), leg.get("base"), leg.get("served"))
    print("  keys", list(leg.keys()))
    print("  verdicts", leg.get("verdicts"))
    print("  rtt", leg.get("round_trip_ms"))
    print("  stop", leg.get("stop"))
    a = leg.get("allow_samples") or []
    if a:
        print("  allow n", len(a), "first", a[0], "last", a[-1])
        texts = {}
        for s in a:
            texts[(s.get("status_text"), s.get("is_running"))] = texts.get((s.get("status_text"), s.get("is_running")), 0) + 1
        print("  allow (status_text,is_running) counts", texts)
    dn = leg.get("deny_samples") or []
    print("  deny n", len(dn))
    for s in dn[:12]:
        print("   ", {k: s.get(k) for k in ("t_s", "button_disabled", "status_text", "step_text", "is_running", "phase", "epoch")})
    if dn:
        print("   last", {k: dn[-1].get(k) for k in ("t_s", "button_disabled", "status_text", "step_text", "is_running", "phase", "epoch")})
        steps = sorted(set(s.get("step_text") for s in dn))
        print("   deny step_texts", steps[:20])
