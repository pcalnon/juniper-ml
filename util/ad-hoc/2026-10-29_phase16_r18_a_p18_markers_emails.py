# Archived 2026-10-29: Phase 16 review, round 18, Lane 16P-R18A (replay and re-derivation of round 17's generated pass, its template's assembly, records, probes and the G5 hand edit) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p18_markers_emails.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# Edited 2026-10-29 for the detect-private-key hook: line 19's PuTTY key-file marker is split by `+`, as the lane split the other nine, so this file never holds one whole; its value is unchanged.
"""Count, per file, whole detect-private-key marker strings and email-address shapes (counts only; nothing printed
from the files). The marker strings are built by concatenation so this file never holds one whole.

Usage: python3 p18_markers_emails.py FILE [FILE ...]
"""

import re
import sys
from pathlib import Path

B = "BEGIN"
MARKERS = [
    B + " RSA PRIVATE KEY", B + " DSA PRIVATE KEY", B + " EC PRIVATE KEY", B + " OPENSSH PRIVATE KEY",
    B + " PRIVATE KEY", B + " ENCRYPTED PRIVATE KEY", B + " SSH2 ENCRYPTED PRIVATE KEY", B + " PGP PRIVATE KEY BLOCK",
    "PuTTY-User-" + "Key-File-2", B + " OpenVPN Static key V1",
]
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
tot_m = tot_e = 0
for p in sys.argv[1:]:
    t = Path(p).read_text(encoding="utf-8", errors="replace")
    m = sum(t.count(x) for x in MARKERS)
    e = len(EMAIL.findall(t))
    tot_m += m
    tot_e += e
    if m or e:
        print(f"{Path(p).name}: markers {m}, email shapes {e}")
print(f"files {len(sys.argv) - 1}; markers {tot_m}; email shapes {tot_e}")
