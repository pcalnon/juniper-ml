#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'span_parity.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R2A: split the port source as the relocator does, and for every paragraph report (a) a double backtick
or an odd backtick count, and (b) any `file:N` / `:N` reference that the relocator's span pairing leaves outside
every span, i.e. one it can never emit a row for. Independent of the fork's scripts."""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


SPAN = re.compile(r"`([^`]+)`")
NAMED = re.compile(r"([\w./-]+\.(?:py|md|js|yaml|yml|toml|txt|lock|cfg|ini)):(\d+)(?:-(\d+))?")
BARE = re.compile(r"(?<![\w.]):(\d+)(?:-(\d+))?")

text = _p16_read(sys.argv[1], encoding="utf-8")
paras = re.split(r"\n\s*\n|\n(?=- )", text)
inside_total = 0
for i, para in enumerate(paras):
    n = para.count("`")
    flags = []
    if "``" in para:
        flags.append("double-backtick")
    if n % 2:
        flags.append(f"odd backticks ({n})")
    spans = [(m.start(), m.end()) for m in SPAN.finditer(para)]
    inside = sum(len(list(re.finditer(f"{NAMED.pattern}|{BARE.pattern}", para[a + 1:b - 1]))) for a, b in spans)
    inside_total += inside
    # references in TRUE code spans: pair backticks naively after collapsing ``x`` to `x`
    fixed = re.sub(r"``([^`]+)``", r"`\1`", para)
    true_spans = [m.group(1) for m in SPAN.finditer(fixed)]
    true_refs = sum(len(list(re.finditer(f"{NAMED.pattern}|{BARE.pattern}", s))) for s in true_spans)
    if flags or true_refs != inside:
        print(f"para {i}: {flags} refs-in-relocator-spans={inside} refs-in-true-spans={true_refs}")
        print("    ", " ".join(para.split())[:300])
print("total refs inside the relocator's spans:", inside_total)
