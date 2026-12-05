#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3A (replay and re-derivation of round 2's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'hygiene_scan.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count secret-shaped and e-mail-shaped tokens in the added lines of a diff. Prints counts and file names only,
never the matched text.

Usage: hygiene_scan.py <diff>
"""
import re
import sys
from collections import Counter
from pathlib import Path

SECRET = re.compile(r"(ghp_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|xox[abprs]-[A-Za-z0-9-]{10,}|AKIA[0-9A-Z]{16}|pypi-[A-Za-z0-9_-]{20,}|sk-[A-Za-z0-9]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")
EMAIL = re.compile(r"\b([A-Za-z0-9._%+-]+)@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,})\b")
HEXISH = re.compile(r"^[0-9a-f]{16,}")
cur = None
sec, mail = Counter(), Counter()
for line in Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace").splitlines():
    if line.startswith("+++ b/"):
        cur = line[6:]
        continue
    if not line.startswith("+") or line.startswith("+++"):
        continue
    if SECRET.search(line):
        sec[cur] += 1
    for m in EMAIL.finditer(line):
        if m.group(1).lower().endswith("noreply") or HEXISH.match(m.group(2)):
            continue
        mail[cur] += 1
print("secret-shaped:", dict(sec) if sec else "none")
print("e-mail-shaped (non-noreply):", dict(mail) if mail else "none")
