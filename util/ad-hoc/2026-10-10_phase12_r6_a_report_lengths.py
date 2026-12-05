# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 6 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R6A.EYWGbA/scripts/report_lengths.py
# Written by Lane 12-R6A (measurement re-creation, on round 5's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round6.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Lane 12-R6A: each verbatim report's declared length against the measured length of its body."""
import re
import sys
from pathlib import Path

text = Path(sys.argv[1]).read_text(encoding="utf-8")
parts = re.split(r"^## (Lane [^\n]+)\n", text, flags=re.M)
for i in range(1, len(parts), 2):
    title, body = parts[i], parts[i + 1]
    m = re.match(r"\n\*agent `[^`]+` · [^*]*· (\d+) chars\*\n\n", body)
    declared = int(m.group(1)) if m else None
    rest = body[m.end():] if m else body
    rest = re.sub(r"\n+---\n*$", "", rest)
    for cand in (rest, rest.rstrip("\n"), rest + "\n"):
        pass
    print(title[:40], "declared", declared, "measured", len(rest.rstrip("\n")), len(rest))
