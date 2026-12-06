# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12A1.zSMUqG/phrase_search.py
# Written by Lane 12-A1 (measurement re-creation, source-first), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Normalized phrase search over files given on argv (read-only).

Usage: python3 -B phrase_search.py <file>... -- <phrase>...
Collapses whitespace, strips leading comment markers per line, and searches case-insensitively,
so a phrase broken across comment lines is still found. Also reports raw-line hits.
"""
import re
import sys

args = sys.argv[1:]
sep = args.index("--")
files, phrases = args[:sep], args[sep + 1:]


def normalize(text):
    lines = []
    for line in text.splitlines():
        s = line.strip()
        s = re.sub(r"^(#+|//+|\*+|>+)\s*", "", s)
        lines.append(s)
    joined = " ".join(lines)
    joined = joined.replace("``", "").replace("`", "")
    joined = re.sub(r"\s+", " ", joined)
    return joined.lower()


for f in files:
    with open(f, encoding="utf-8") as fh:
        raw = fh.read()
    norm = normalize(raw)
    for p in phrases:
        pn = re.sub(r"\s+", " ", p.replace("`", "")).lower()
        n_norm = norm.count(pn)
        raw_hits = [i + 1 for i, line in enumerate(raw.splitlines()) if p.lower() in line.lower()]
        print(f"{f.rsplit('/', 1)[-1]}\t{p!r}\tnormalized_hits={n_norm}\traw_line_hits={raw_hits}")
