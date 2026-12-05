# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12B2.PE50ln/scan_mentions.py
# Written by Lane 12-B2 (analysis review, adversarial on universal claims and omissions), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""List lines mentioning the guard/watchdog/status-bar lane, with the enclosing finding entry and phase, for a ledger copy."""
import re
import sys

path = sys.argv[1]
mode = sys.argv[2] if len(sys.argv) > 2 else "open"
with open(path, encoding="utf-8") as fh:
    L = fh.read().split("\n")
heads = [(i, l) for i, l in enumerate(L) if re.match(r"^\*\*(F-[A-Z0-9]+-\d+[a-z]?) — ", l)]
phases = [(i, l) for i, l in enumerate(L) if l.startswith("## ")]
subs = [(i, l) for i, l in enumerate(L) if l.startswith("### ")]


def enclosing(i, arr):
    cur = None
    for j, l in arr:
        if j <= i:
            cur = (j, l)
        else:
            break
    return cur


pat = re.compile(sys.argv[3] if len(sys.argv) > 3 else r"watchdog|running=|METRICS_STORE_STRAND|stale bound", re.I)
open_ids = set("F-CANOPY-064 F-CANOPY-065 F-CASCOR-001 F-CASCOR-002 F-CANOPY-001 F-CANOPY-012 F-CANOPY-013 F-CANOPY-018 F-CANOPY-028 F-CANOPY-032 F-CANOPY-033 F-CANOPY-034 F-CANOPY-049 F-CANOPY-051 F-CANOPY-057 F-CANOPY-060 F-CANOPY-063 F-CANOPY-066 F-CANOPY-067 F-ML-002".split())
for i, l in enumerate(L):
    if not pat.search(l):
        continue
    h = enclosing(i, heads)
    p = enclosing(i, phases)
    s = enclosing(i, subs)
    hid = re.match(r"^\*\*(F-[A-Z0-9]+-\d+[a-z]?)", h[1]).group(1) if h else None
    in_entry = bool(h and p and h[0] > p[0])
    if mode == "open" and not (in_entry and hid in open_ids):
        continue
    if mode == "owed" and not (s and "Still owed" in s[1] and (not in_entry or True)):
        continue
    print(i + 1, (hid if in_entry else "-"), "|", (s[1][:40] if s else ""), "|", l[:220])
