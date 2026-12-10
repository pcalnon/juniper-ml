#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 25, Lane 16P-R25A (replay and re-derivation of round 24's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p15_new_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R25A probe 15: list every line-number citation (`:N` or `:N-M` in a code span, and `file.ext:N`) that
round 24's pass adds, i.e. that occurs in a substitution's new text more often than in its old text, with a few words
of context before it, so each can be checked against the file it names.
Usage: python3 p15_new_cites.py <pass.py>"""
import importlib.util
import re
import sys
from collections import Counter

spec = importlib.util.spec_from_file_location("pass_r24", sys.argv[1])
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
CITE = re.compile(r"(`[^`]*:\d+(?:-\d+)?`)")
for k, (path, old, new) in enumerate(mod.SUBS):
    o = Counter(CITE.findall(" ".join(old.split())))
    n_text = " ".join(new.split())
    n = Counter(CITE.findall(n_text))
    added = n - o
    for cite in added:
        for m in re.finditer(re.escape(cite), n_text):
            ctx = n_text[max(0, m.start() - 70) : m.end() + 25]
            print(f"sub {k:2d} {path.rsplit('/', 1)[-1][:30]}: {cite}  ...{ctx}...")
            break
