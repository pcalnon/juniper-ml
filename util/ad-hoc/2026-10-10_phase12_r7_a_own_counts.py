# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 7 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R7A.5JjGiQ/bin/own_counts.py
# Written by Lane 12-R7A (measurement re-creation, on round 6's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round7.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Lane 12-R7A's own counts reader (independent of e2e_finding_triage.py).

Finding = a bold header '**F-<AREA>-<NNN>[x] — ...**' (may wrap lines). For each id, all such headers are
collected; the status is the LAST status keyword in the id's FIRST header (and differences across its headers
are reported); the severity is the first P-token in the header's LAST parenthetical group.
"""
import collections
import re
import sys

with open(sys.argv[1], encoding="utf-8") as fh:
    text = fh.read()
hdr_re = re.compile(r"^\*\*(F-[A-Z0-9]+-\d{3}[a-z]?) — ", re.M)
STAT = re.compile(r"\b(OPEN|FIXED|ACCEPTED|WITHDRAWN|HEALED|CLOSED|RESOLVED)\b")
PTOK = re.compile(r"\bP[0-3](?:/P[0-3])?\b")
heads = collections.OrderedDict()
for m in hdr_re.finditer(text):
    end = text.find("**", m.end())
    h = text[m.start():end + 2].replace("\n", " ")
    heads.setdefault(m.group(1), []).append((text.count("\n", 0, m.start()) + 1, h))
rows = []
for fid, hs in heads.items():
    line, h = hs[0]
    stats = STAT.findall(h)
    status = stats[-1] if stats else "?"
    close = h.rfind(")")
    depth, i = 0, close
    while i >= 0:
        if h[i] == ")":
            depth += 1
        elif h[i] == "(":
            depth -= 1
            if depth == 0:
                break
        i -= 1
    paren = h[i:close + 1] if i >= 0 else ""
    p = PTOK.findall(paren)
    allp = PTOK.findall(h)
    sev = p[0] if p else (allp[0] if allp else "-")
    other = sorted({(STAT.findall(x)[-1] if STAT.findall(x) else "?") for _, x in hs[1:]})
    rows.append((fid, line, status, sev, len(hs), other))
c = collections.Counter(r[2] for r in rows)
print("ids:", len(rows), dict(c))
op = [r for r in rows if r[2] == "OPEN"]
print("open by sev:", dict(collections.Counter(r[3] for r in op)))
for r in rows:
    if r[2] not in ("FIXED", "OPEN") or r[4] > 1 or r[2] == "OPEN":
        print(r)
