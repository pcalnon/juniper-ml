# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 7 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R7B.YMiD9P/mentions.py
# Written by Lane 12-R7B (analysis review, adversarial, on round 6's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round7.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/unused-import: an import nothing reads is gone),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Lane 12-R7B: every line of the round-6 ledger and README mentioning F-CANOPY-069/-070/-071, with a P1/P2 token nearby."""
import os
import re

SCR = os.path.dirname(os.path.abspath(__file__))
pat = re.compile(r"F-CANOPY-0?(069|070|071)|-0?(69|70|71)\b")
for fn in ("ledger_r6.md", "readme_r6.md"):
    with open(os.path.join(SCR, fn), encoding="utf-8") as f:
        lines = f.read().split("\n")
    print("=====", fn)
    for i, line in enumerate(lines, 1):
        if pat.search(line):
            toks = re.findall(r"\bP[0-3]\b", line)
            print(f"{i}\t{'/'.join(toks) or '-'}\t{line[:230]}")
