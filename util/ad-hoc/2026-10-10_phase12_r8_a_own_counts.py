#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 8 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R8A.KEhEbh/bin/own_counts.py
# Written by Lane 12-R8A (measurement re-creation, on round 7's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round8.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Lane 12-R8A's own finding counter, written independently of e2e_finding_triage.py.

Rule: a finding header starts a line with ``**F-<AREA>-<NNN> — `` and runs to the next ``**`` (it may span
lines). Its disposition is the LAST disposition word (OPEN, FIXED, HEALED, ACCEPTED, WITHDRAWN; upper case
only) in the header; its rating is the first P-token of the header's LAST top-level parenthetical (scanned
with paren depth), or, if the header has no parenthetical, the first P-token anywhere. Duplicated ids are
reported. With --show ID, print that header's last parenthetical.
"""
import collections
import re
import sys

START = re.compile(r"^\*\*(F-[A-Z0-9]+-\d+[a-z]?) — ")
DISP = re.compile(r"\b(OPEN|FIXED|HEALED|ACCEPTED|WITHDRAWN)\b")
PRI = re.compile(r"\b(P0/P1|P0|P1|P2|P3|CRITICAL|LEDGER)\b")


def top_parens(s):
    """Top-level (depth-1) parenthetical groups of s, in order."""
    out, depth, start = [], 0, None
    for i, ch in enumerate(s):
        if ch == "(":
            if depth == 0:
                start = i
            depth += 1
        elif ch == ")" and depth > 0:
            depth -= 1
            if depth == 0:
                out.append(s[start + 1:i])
    return out


def headers(text):
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        m = START.match(lines[i])
        if not m:
            i += 1
            continue
        buf, j = lines[i][2:], i
        while "**" not in buf and j + 1 < len(lines):
            j += 1
            buf += " " + lines[j]
        body = buf.split("**", 1)[0]
        yield m.group(1), i + 1, " ".join(body.split())
        i = j + 1


def main():
    with open(sys.argv[1], encoding="utf-8") as fh:
        text = fh.read()
    show = sys.argv[3] if len(sys.argv) > 3 and sys.argv[2] == "--show" else None
    rows, dups = collections.OrderedDict(), collections.Counter()
    for fid, ln, body in headers(text):
        dups[fid] += 1
        if fid in rows:
            continue
        pars = top_parens(body)
        par = pars[-1] if pars else body
        disp = DISP.findall(body)
        pri = PRI.findall(par) or PRI.findall(body)
        rows[fid] = {"ln": ln, "status": disp[-1] if disp else "?", "pri": pri[0] if pri else "?"}
        if show == fid:
            print("LAST PAREN:", par)
    print(f"ids: {len(rows)}; ids with >1 header: {[k for k, v in dups.items() if v > 1]}")
    st = collections.Counter(r["status"] for r in rows.values())
    print("status:", dict(st))
    op = {k: r for k, r in rows.items() if r["status"] in ("OPEN", "?")}
    print("open:", len(op), "by rating:", dict(collections.Counter(r["pri"] for r in op.values())))
    for p in ("P0", "P0/P1", "P1"):
        print(f"open {p}:", sorted(k for k, r in op.items() if r["pri"] == p))
    print("open P2:", sorted(k for k, r in op.items() if r["pri"] == "P2"))
    print("open other:", sorted((k, r["pri"]) for k, r in op.items() if r["pri"] not in ("P0", "P0/P1", "P1", "P2")))
    print("status ?:", sorted(k for k, r in rows.items() if r["status"] == "?"))


if __name__ == "__main__":
    main()
