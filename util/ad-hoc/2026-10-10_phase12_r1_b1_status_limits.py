# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12b1.Lp9zxj/status_limits.py
# Written by Lane 12-B1 (analysis review, adversarial against closure), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
import re
import sys

with open(sys.argv[1], encoding="utf-8") as fh:
    lines = fh.read().split("\n")
spans = ((8256, r"^`update_unified_status_bar`"), (9144, r"^- \*\*Status 2026-10-05"), (10737, r"^- \*\*The watchdog\*\*"))
keys = ["4.4.1", "cascor training", "headless", "item 25", "item 28", "demo", "not tested live", "4.2.0", "one session"]
for start, stop_pat in spans:
    seg = []
    for i in range(start - 1, start + 25):
        if re.match(stop_pat, lines[i]):
            break
        seg.append(lines[i])
    txt = " ".join(seg).lower()
    print(start, len(seg), "lines;", {k: (k.lower() in txt) for k in keys})
