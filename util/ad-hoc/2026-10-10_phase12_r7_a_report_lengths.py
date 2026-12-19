# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 7 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R7A.5JjGiQ/bin/report_lengths.py
# Written by Lane 12-R7A (measurement re-creation, on round 6's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round7.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Measure each lane report's body length in the round-6 reports file against its declared 'NNNN chars'."""
import re
import sys

with open(sys.argv[1], encoding="utf-8") as fh:
    text = fh.read()
parts = re.split(r"^## ", text, flags=re.M)[1:]
for part in parts:
    title, _, rest = part.partition("\n")
    m = re.search(r"^\*agent `[^`]+` · .*· (\d+) chars\*\n", rest, re.M)
    if not m:
        print(title, "no declared length")
        continue
    body = rest[m.end():]
    body = body.lstrip("\n")
    body = re.sub(r"\n+---\n*\Z", "", body)
    for variant, b in (("as-is", body), ("rstrip", body.rstrip("\n"))):
        print(f"{title[:40]:40} declared {m.group(1)} measured[{variant}] {len(b)}")
