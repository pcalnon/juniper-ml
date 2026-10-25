#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4B (adversarial on round 3's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p24_ledger_hashes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4B probe 24, step 1: every backticked 8-40 hex token in the freeze's ledger, written one per line to
freeze/ledger_hex_tokens.txt for `git cat-file --batch-check` (run separately, as plain git), with the first ledger
line citing each in freeze/ledger_hex_first_line.json.
"""
import json
import re
import sys
from pathlib import Path

D = Path(sys.argv[1]) / "freeze"
first = {}
for i, ln in enumerate((D / "ledger.md").read_text(encoding="utf-8").splitlines(), 1):
    for m in re.finditer(r"`([0-9a-f]{8,40})`", ln):
        first.setdefault(m.group(1), i)
(D / "ledger_hex_tokens.txt").write_text("\n".join(sorted(first)) + "\n", encoding="utf-8")
(D / "ledger_hex_first_line.json").write_text(json.dumps(first), encoding="utf-8")
print("tokens:", len(first))
