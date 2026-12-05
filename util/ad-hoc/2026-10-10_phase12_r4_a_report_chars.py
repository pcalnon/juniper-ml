# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 4 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R4A.B86lgL/bin/report_chars.py
# Written by Lane 12-R4A (measurement re-creation, on round 3's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round4.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Measure each lane section's body length in a verbatim-reports file against the char count its header declares."""
import re
import sys

with open(sys.argv[1], encoding="utf-8") as fh:
    text = fh.read()
parts = re.split(r"(?m)^## (Lane [^\n]*)\n", text)
for i in range(1, len(parts), 2):
    title, body = parts[i], parts[i + 1]
    m = re.search(r"\*agent `[^`]+` · [^*]*· (\d+) chars\*\n\n", body)
    declared = int(m.group(1)) if m else None
    rest = body[m.end():] if m else body
    rest = re.sub(r"\n\n---\n*$", "", rest).rstrip("\n")
    print(f"{title[:40]:40s} declared {declared} measured {len(rest)} (+/- trailing)")
