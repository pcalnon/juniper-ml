<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 8 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R8B.h5n4yT/bin/demo_epoch_rate.py
# Written by Lane 12-R8B (analysis review, adversarial, on round 7's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round8.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Read the demo legs' server epoch counter against sample time from the latency drive JSON (read only).

The demo increments its epoch once per emitted metrics frame (demo_mode.py _emit_training_metrics), so the
epoch's rate over time is the demo stream's metrics-frame rate. Prints per-leg rate and per-phase rates.
"""
import json
import subprocess
import sys
<<<<<<< HEAD
<<<<<<< HEAD
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

W = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
=======

W = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

W = str(Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
P = "reports/e2e-canopy-2026-09-02/pacer-merged-live/2026-10-10_allow_arm_latency_drive.json"
d = json.loads(subprocess.run(["git", "-C", W, "show", f"2df398ec:{P}"], check=True, capture_output=True).stdout)
for i, leg in enumerate(d["legs"]):
    for key, val in leg.items():
        if isinstance(val, list) and val and isinstance(val[0], dict) and "epoch" in val[0] and "t_s" in val[0]:
            rows = [(r["t_s"], r["epoch"], r.get("phase")) for r in val if isinstance(r.get("epoch"), int)]
            if len(rows) < 2:
                continue
            t0, e0, _ = rows[0]
            t1, e1, _ = rows[-1]
            rate = (e1 - e0) / (t1 - t0) if t1 > t0 else float("nan")
            print(f"leg {i} {leg.get('name', leg.get('url', ''))} {key}: n={len(rows)} t {t0:.1f}-{t1:.1f}s epochs {e0}-{e1}: {rate:.2f} frames/s")
            # biggest single-step jumps
            jumps = sorted(((rows[k + 1][1] - rows[k][1], rows[k][0], rows[k + 1][0], rows[k][2], rows[k + 1][2]) for k in range(len(rows) - 1)), reverse=True)[:5]
            print("   largest jumps (d_epoch, t_from, t_to, phase_from, phase_to):", jumps)
            ph = {}
            for k in range(len(rows) - 1):
                p = rows[k][2]
                ph.setdefault(p, [0, 0.0])
                ph[p][0] += rows[k + 1][1] - rows[k][1]
                ph[p][1] += rows[k + 1][0] - rows[k][0]
            print("   by phase at interval start:", {p: (n, round(t, 1), round(n / t, 2) if t else None) for p, (n, t) in ph.items()})
sys.exit(0)
