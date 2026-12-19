# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 9 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R9A.qrbWIB/bin/own_counts.py
# Written by Lane 12-R9A (measurement re-creation, on round 8's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round9.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Lane 12-R9A's own reader for the ledger's finding counts (independent of e2e_finding_triage.py).

A finding header is a bold span at a line start: ``**F-<AREA>-<NNN>[ (aside)] — <text>**`` (it may wrap lines).
The FIRST such header per id is the entry. Its disposition is the LAST of FIXED / HEALED / ACCEPTED / WITHDRAWN /
OPEN anywhere in the header (none named -> OPEN), and its severity the first P0/P1/P2 (or P0/P1) token in the
header's LAST parenthetical group that names one, else the first anywhere. Prints totals, open by severity, ids.
"""
import re
import sys
from collections import Counter

with open(sys.argv[1], encoding="utf-8") as fh:
    text = fh.read()
seen = {}
for m in re.finditer(r"(?m)^\*\*(F-[A-Z0-9]+-\d{3}[a-z]?)((?: \([^)]*\))?) — ", text):
    fid = m.group(1)
    if fid in seen:
        continue
    end = text.find("**", m.end())
    seen[fid] = " ".join((m.group(2) + " " + text[m.end():end]).split())
disp, sev = {}, {}
for fid, body in seen.items():
    words = re.findall(r"\b(FIXED|HEALED|ACCEPTED|WITHDRAWN|OPEN)\b", body)
    disp[fid] = words[-1] if words else "OPEN(none named)"
    groups = re.findall(r"\(([^()]*)\)", body)
    s = None
    for g in reversed(groups):
        t = re.search(r"\b(P0/P1|P0|P1|P2)\b", g)
        if t:
            s = t.group(1)
            break
    if s is None:
        t = re.search(r"\b(P0/P1|P0|P1|P2|LEDGER|CRITICAL)\b", body)
        s = t.group(1) if t else "?"
    sev[fid] = s
print("findings:", len(seen))
c = Counter("FIXED" if v in ("FIXED", "HEALED") else v for v in disp.values())
print("dispositions (HEALED folded into FIXED):", dict(c), "| HEALED:", sum(v == "HEALED" for v in disp.values()))
openids = sorted(k for k, v in disp.items() if v.startswith("OPEN"))
print("open:", len(openids), "by severity:", dict(Counter(sev[k] for k in openids)))
for s_ in ("P0", "P0/P1", "P1"):
    print(f"open {s_}:", [k for k in openids if sev[k] == s_])
print("open, no disposition named:", [k for k in openids if disp[k] != "OPEN"])
for k in ("F-CANOPY-069", "F-CANOPY-070", "F-CANOPY-071"):
    print(k, disp.get(k), sev.get(k))
