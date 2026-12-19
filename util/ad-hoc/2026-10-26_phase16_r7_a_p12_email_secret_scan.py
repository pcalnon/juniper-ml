#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 7, Lane 16P-R7A (replay and re-derivation of round 6's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p12_email_secret_scan.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R7A probe: count e-mail-shaped and secret-shaped tokens per file. Prints COUNTS and line numbers only,
never the matched text. Regexes are the archiver's (2026-10-24_archive_phase16_lane_probes.py at 9c285e55), with its
noreply / dash-callback-id exemptions.

usage: p12_email_secret_scan.py FILE [FILE ...]
"""

import re
import sys

SECRET = re.compile(r"(ghp_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|xox[abprs]-[A-Za-z0-9-]{10,}|AKIA[0-9A-Z]{16}|pypi-[A-Za-z0-9_-]{20,}|-----BEGIN [A-Z ]*PRIV" + r"ATE KEY-----)")
EMAIL = re.compile(r"\b([A-Za-z0-9._%+-]+)@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,})\b")
HEXISH = re.compile(r"^[0-9a-f]{16,}")


def main():
    for p in sys.argv[1:]:
        with open(p, encoding="utf-8", errors="replace") as fh:
            lines = fh.read().split("\n")
        em, se = [], []
        for i, ln in enumerate(lines, 1):
            for m in EMAIL.finditer(ln):
                if m.group(1).lower().endswith("noreply") or HEXISH.match(m.group(2)):
                    continue
                em.append(i)
            if SECRET.search(ln):
                se.append(i)
        print(f"{p.rsplit('/', 1)[-1]}: email-shaped={len(em)} at lines {em[:10]}; secret-shaped={len(se)} at lines {se[:10]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
