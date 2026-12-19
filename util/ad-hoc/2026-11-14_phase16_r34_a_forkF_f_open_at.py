#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF/f_open_at.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 3 open() closed.
"""Fork F (Lane 16P-R34A): from `gh pr list --state all` rows (number, state, createdAt, closedAt, mergedAt), compute
the PRs open at given instants and compare the set at the final read with the kept by-PR file's.

usage: f_open_at.py <recent rows tsv> <open-now tsv> <kept bypr file> <instant> [<instant> ...]
An old PR missing from the recent rows but open now is added from the open-now list (it was open at every instant
after its creation).
"""
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


rows = {}
for ln in _p16_lines(sys.argv[1], encoding="utf-8"):
    f = ln.rstrip("\n").split("\t")
    if len(f) == 5 and f[0].isdigit():
        rows[int(f[0])] = (f[2], None if f[3] == "-" else f[3], f[1])
for ln in _p16_lines(sys.argv[2], encoding="utf-8"):
    f = ln.rstrip("\n").split("\t")
    if len(f) == 2 and f[0].isdigit() and int(f[0]) not in rows:
        rows[int(f[0])] = (f[1], None, "OPEN")
kept = sorted({int(ln.split(" ", 1)[0]) for ln in _p16_lines(sys.argv[3], encoding="utf-8") if ln.strip()})
print(f"rows {len(rows)}; lowest number in the recent rows {min(rows)}; kept set {len(kept)}")
for inst in sys.argv[4:]:
    open_then = sorted(n for n, (c, x, _s) in rows.items() if c <= inst and (x is None or x > inst))
    print(f"open at {inst}: {len(open_then)}")
    if inst == sys.argv[4]:
        print("  in mine, not kept:", sorted(set(open_then) - set(kept)))
        print("  in kept, not mine:", sorted(set(kept) - set(open_then)))
