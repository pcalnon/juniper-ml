# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 6 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R6A.EYWGbA/scripts/own_counts.py
# Written by Lane 12-R6A (measurement re-creation, on round 5's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round6.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Lane 12-R6A's own count reader, independent of e2e_finding_triage.py's rules.

For each first ``**F-<AREA>-<NNN> — ...**`` header: the status is the LAST case-sensitive status word
(OPEN / FIXED / HEALED / ACCEPTED / WITHDRAWN) anywhere in the header; the priority is the first
P-token inside the header's LAST top-level parenthetical. Prints totals and any header where the
first-P-token-anywhere rule (the triage's) would differ from mine."""
import collections
import re
import sys
from pathlib import Path

text = Path(sys.argv[1]).read_text(encoding="utf-8")
seen = {}
for m in re.finditer(r"^\*\*(F-[A-Z0-9]+-\d+[a-z]?) — (.*?)\*\*", text, re.M | re.S):
    fid, body = m.group(1), " ".join(m.group(2).split())
    if fid in seen:
        continue
    # last top-level parenthetical
    depth, start, last = 0, None, None
    for i, ch in enumerate(body):
        if ch == "(":
            if depth == 0:
                start = i
            depth += 1
        elif ch == ")" and depth:
            depth -= 1
            if depth == 0:
                last = body[start + 1:i]
    par = last or ""
    st = re.findall(r"\b(OPEN|FIXED|HEALED|ACCEPTED|WITHDRAWN)\b", body)
    status = st[-1] if st else "?"
    pm = re.search(r"\b(P0/P1|P0|P1|P2|CRITICAL|LEDGER)\b", par)
    pri = pm.group(1) if pm else "?"
    first_any = re.search(r"\b(P0/P1|P0|P1|P2|CRITICAL|LEDGER)\b", body)
    seen[fid] = (status, pri, first_any.group(1) if first_any else "?")

c = collections.Counter(s for s, _p, _f in seen.values())
print("total", len(seen), dict(c))
op = {k: v for k, v in seen.items() if v[0] == "OPEN"}
print("open by pri", dict(collections.Counter(p for _s, p, _f in op.values())))
print("open P1:", sorted(k for k, v in op.items() if v[1] == "P1"))
for k, v in sorted(seen.items()):
    if v[1] != v[2]:
        print("pri-rule differs:", k, v)
for k in ("F-CANOPY-069", "F-CANOPY-070", "F-CANOPY-065", "F-CANOPY-004"):
    print(k, seen.get(k))
