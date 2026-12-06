# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17A (replay and re-derivation of round 16's generated pass, its template's assembly, records, probes and the CodeQL fixer's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p17_markers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R17A probe 17: whole detect-private-key markers, secret shapes and e-mail shapes in the given files.

The marker strings are built by concatenation so this file never holds one whole. Prints counts and file names only,
never a matched value.

Usage: python3 p17_markers.py <file> [...]
"""

import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


MARKERS = ["-----" + "BEGIN " + k + "PRIVATE" + " KEY" for k in ("", "RSA ", "DSA ", "EC ", "OPENSSH ", "PGP ")] + ["PuTTY-User-Key-File-" + "2", "BEGIN " + "SSH2 ENCRYPTED PRIVATE KEY"]
SECRET = re.compile("(gh" + "p_[A-Za-z0-9]{20,}|gh" + "o_[A-Za-z0-9]{20,}|github" + "_pat_[A-Za-z0-9_]{20,}|xox[abprs]-[A-Za-z0-9-]{10,}|AK" + "IA[0-9A-Z]{16}|py" + "pi-[A-Za-z0-9_-]{20,}|AGE-" + "SECRET-KEY-1)")
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b")
tot = {"marker": 0, "secret": 0, "email": 0}
for f in sys.argv[1:]:
    t = _p16_read(f, encoding="utf-8", errors="replace")
    m = sum(t.count(x) for x in MARKERS)
    s = len(SECRET.findall(t))
    e = len([x for x in EMAIL.findall(t) if not x.split("@")[0].lower().endswith("noreply")])
    tot["marker"] += m
    tot["secret"] += s
    tot["email"] += e
    if m or s or e:
        print(f"{f.rsplit('/', 1)[-1]}: markers {m}, secret shapes {s}, email shapes {e}")
print(f"files {len(sys.argv) - 1}: {tot}")
