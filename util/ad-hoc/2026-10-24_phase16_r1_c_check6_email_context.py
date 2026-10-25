#!/usr/bin/env python3
# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-C (records, consistency, conventions and hygiene) (lane 'c').
# Its own probe, copied from the lane's tmpfs scratch path 'check6_email_context.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed, 0 unused import(s), 0 unread global(s) renamed.
"""Show where email-address-like strings occur in a file, with every address MASKED.
Prints line number, the masked line (trimmed), and a shape description of the local part and domain
(lengths and TLD only) so the kind of address can be judged without disclosing it."""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


EMAIL = re.compile(r"([A-Za-z0-9._%+-]+)@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.([A-Za-z]{2,}))")
path = sys.argv[1]
for n, line in enumerate(_p16_lines(path, encoding="utf-8", errors="replace"), 1):
    ms = list(EMAIL.finditer(line))
    if not ms:
        continue
    shapes = [f"local:{len(m.group(1))}ch domain:{len(m.group(2))}ch tld:.{m.group(3)}" for m in ms]
    masked = EMAIL.sub("<EMAIL>", line.rstrip("\n"))
    print(f"{n}: {masked[:200]}  [{'; '.join(shapes)}]")
