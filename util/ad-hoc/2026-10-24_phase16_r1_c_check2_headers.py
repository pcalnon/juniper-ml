#!/usr/bin/env python3
# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-C (records, consistency, conventions and hygiene) (lane 'c').
# Its own probe, copied from the lane's tmpfs scratch path 'check2_headers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed, 0 unused import(s), 0 unread global(s) renamed.
"""Lane 16P-C item 2: parse the edited/new headers the way e2e_finding_triage.py does,
and report each header's length, tail-170, the FIXED/ACCEPTED/WITHDRAWN tokens in the tail,
the first severity token, and the remainder of the header's line after the closing **.
Also report where each id's FIRST bold-header match sits (the triage keeps the first).
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


path = sys.argv[1]
ids = sys.argv[2:]
text = _p16_read(path, encoding="utf-8")
PRI = re.compile(r"\b(P0/P1|P0|P1|P2|CRITICAL|LEDGER)\b")
for m in re.finditer(r"^\*\*(F-[A-Z0-9]+-\d+[a-z]?) — (.*?)\*\*", text, re.M | re.S):
    fid = m.group(1)
    if fid not in ids:
        continue
    raw = m.group(2)
    body = " ".join(raw.split())
    tail = body[-170:]
    line_no = text.count("\n", 0, m.start()) + 1
    line_end = text.find("\n", m.end())
    rest = text[m.end():line_end]
    pri = PRI.search(body)
    print(f"== {fid} at line {line_no}; header span chars {m.end() - m.start()}; newline inside header: {chr(10) in raw}")
    print("   first severity token:", pri.group(1) if pri else None)
    for tok in ("FIXED", "HEALED", "ACCEPTED", "WITHDRAWN"):
        mm = [x.start() for x in re.finditer(r"\b" + tok + r"\b", tail, re.I)]
        if mm:
            print(f"   tail has {tok} at offsets {mm} (of {len(tail)})")
    print("   tail-170:", tail)
    print("   rest-of-line after closing ** :", len(rest), "chars")
    ids = [i for i in ids if i != fid]
print("ids with no header match:", ids)
