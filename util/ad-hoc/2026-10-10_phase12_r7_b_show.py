# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 7 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R7B.YMiD9P/show.py
# Written by Lane 12-R7B (analysis review, adversarial, on round 6's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round7.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Print selected lines (1-based) of a file: show.py FILE a[-b] [c[-d] ...]

FILE may be relative to this script's directory. Shorthands: M/ -> canopy/25c5c887/, P/ -> canopy/4f69524b/,
V/ -> canopy/v0.8.1/, dm -> src/frontend/dashboard_manager.py, mp -> src/frontend/components/metrics_panel.py
"""
import os
import sys

SCR = os.path.dirname(os.path.abspath(__file__))
SH = {
    "dm": "src/frontend/dashboard_manager.py",
    "mp": "src/frontend/components/metrics_panel.py",
    "cc": "src/canopy_constants.py",
    "main": "src/main.py",
    "um": "docs/USER_MANUAL.md",
    "bridge": "src/frontend/assets/ws_dash_bridge.js",
    "wsc": "src/frontend/assets/websocket_client.js",
    "cl": "CHANGELOG.md",
    "demo": "docs/demo/DEMO_MODE_QUICK_START.md",
}
REV = {"M": "canopy/25c5c887", "P": "canopy/4f69524b", "V": "canopy/v0.8.1"}


def resolve(p):
    if "/" in p and p.split("/", 1)[0] in REV:
        r, rest = p.split("/", 1)
        rest = SH.get(rest, rest)
        return os.path.join(SCR, REV[r], rest)
    if os.path.isabs(p):
        return p
    return os.path.join(SCR, p)


path = resolve(sys.argv[1])
with open(path, encoding="utf-8", errors="replace") as f:
    lines = f.read().split("\n")
for spec in sys.argv[2:]:
    if "-" in spec:
        a, b = spec.split("-")
        a, b = int(a), int(b)
    else:
        a = b = int(spec)
    for i in range(a, b + 1):
        if 1 <= i <= len(lines):
            print(f"{i}\t{lines[i-1]}")
    print("----")
