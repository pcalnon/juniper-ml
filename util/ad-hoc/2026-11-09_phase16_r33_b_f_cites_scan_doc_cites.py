#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_cites/scan_doc_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R33B fork f_cites: in a file's line range, list every backticked line cite whose preceding context (180
characters, across line wraps) names one of the documents round 32 changed, by any of the names the artifact uses.

Usage: python3 scan_doc_cites.py <file> <first_line> <last_line>
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


NAMES = [
    r"ledger", r"\bh1025\b", r"this file", r"the parent", r"parent's", r"\bparent\b", r"Instruments",
    r"PR body", r"archive record", r"probe-archive record", r"probe_archive_runs", r"\br25f\b", r"\br28rp\b",
    r"\br30f\b", r"\br31rp\b", r"\br31f\b", r"\br32rp\b", r"round-25 frozen", r"round-28 reports-in",
    r"round-30 frozen", r"round-31 reports-in", r"round-31 frozen", r"round-32 reports-in", r"O13", r"C6",
    r"Consensus record", r"record's", r"banner", r"Git state", r"step 2", r"landing", r"Supersedes", r"G-TMP",
    r"HANDOFF_2026-10-25_canopy-phase16-linux", r"HANDOFF_2026-10-03_canopy-consolidated", r"\bhere\b", r"\bthere\b",
]
pat_names = re.compile("|".join(NAMES))
L = _p16_read(sys.argv[1], encoding="utf-8").splitlines()
a, b = int(sys.argv[2]), int(sys.argv[3])
offs, txt = [], ""
for i in range(a - 1, min(b, len(L))):
    offs.append((len(txt), i + 1))
    txt += L[i].strip() + " "


def line_of(pos):
    ln = offs[0][1]
    for o, n in offs:
        if o <= pos:
            ln = n
        else:
            break
    return ln


for m in re.finditer(r"`([^`\s]*?):([0-9]+)(?:-([0-9]+))?`", txt):
    if m.group(1):  # a file-qualified cite such as `util/x.py:12`: target named in the cite itself
        tgt = m.group(1)
        if not re.search(r"EVIDENCE\.md|HANDOFF_|probe_archive_runs|phase16_pr_body_draft", tgt):
            continue
    ctx = txt[max(0, m.start() - 180):m.start()]
    if not m.group(1) and not pat_names.search(ctx[-110:]):
        continue
    print(f":{line_of(m.start())}: {m.group(0)}  <<{ctx[-180:]}|{txt[m.end():m.end() + 50]}>>")
