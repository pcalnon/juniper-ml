#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkB/b_tail_types.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R34A fork B: print the `type` and `timestamp` keys of the last N records of a transcript, and the line,
type and timestamp of every record whose type is `relocated` (the record the artifact uses for a transcript's move
between project directories). Prints no other key.

usage: b_tail_types.py <transcript.jsonl> <N>
"""
import json
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


path, n_tail = sys.argv[1], int(sys.argv[2])
recs = []
for n, line in enumerate(_p16_lines(path, encoding="utf-8", errors="replace"), 1):
    try:
        rec = json.loads(line)
    except ValueError:
        rec = {"type": "unparsed"}
    recs.append((n, rec.get("type"), rec.get("timestamp")))
print("lines", len(recs))
for r in recs:
    if r[1] == "relocated":
        print("relocated record:", r)
print("tail:")
for r in recs[-n_tail:]:
    print("  ", r)
