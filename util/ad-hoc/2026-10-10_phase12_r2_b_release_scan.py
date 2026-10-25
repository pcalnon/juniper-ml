<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 2 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12r2b.loIQUO/release_scan.py
# Written by Lane 12-R2B (analysis review, adversarial, on round 1's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round2.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""For each canopy release tag: does dashboard_manager.py carry the running= guard, the strand watchdog, and the
Live Dataset Switch output inside the status-bar feeder on fast-update-interval? Read-only (git show)."""
import subprocess, re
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
tags = ["v0.5.0", "v0.6.0", "v0.7.0", "v0.8.0", "v0.8.1", "4f69524b", "25c5c887"]
for t in tags:
    r = subprocess.run(["git", "-C", REPO, "show", f"{t}:src/frontend/dashboard_manager.py"], capture_output=True, text=True)
    s = r.stdout
    if r.returncode:
        print(t, "no dashboard_manager.py", r.stderr[:100]); continue
    guard = bool(re.search(r'running\s*=\s*\[\s*\(\s*Output\(\s*["\']metrics-store-interval["\']', s))
    watchdog = "__metricsStoreDisabledSince" in s
    switch_out = 'Output("live-dataset-switch-button", "disabled")' in s or "Output('live-dataset-switch-button', 'disabled')" in s
    # find the status bar callback: decorator block preceding def update_unified_status_bar
    m = re.search(r'@self\.app\.callback\((.{0,3000}?)\)\s*\n\s*def update_unified_status_bar', s, re.S)
    block = m.group(1) if m else ""
    sb_inputs = re.findall(r'Input\(\s*["\']([^"\']+)["\']\s*,\s*["\']([^"\']+)["\']', block)
    sb_switch = "live-dataset-switch-button" in block
    print(f"{t}: guard={guard} watchdog={watchdog} switch_output_anywhere={switch_out} status_bar_inputs={sb_inputs} status_bar_writes_switch={sb_switch}")
