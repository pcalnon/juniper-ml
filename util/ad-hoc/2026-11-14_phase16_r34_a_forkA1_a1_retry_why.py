#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA1/a1_retry_why.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork A1 of Lane 16P-R34A: why a GROW window's wrap was retried narrower.

usage (from a scratch root): a1_retry_why.py <builder.py> <source spec> <out spec> FILECONST=path ...

Wraps the builder's ``wrap`` so that, for every call whose result holds a continuation line that ``opens`` refuses,
it prints the width and the first 70 characters of each refused line, with which operand of ``opens`` refused it (the
OPENS pattern, or the column-0 ``#`` rule). The builder's logic is unchanged; its own output is discarded.
"""
import contextlib
import importlib.util
import io
import sys

builder, src, out = sys.argv[1], sys.argv[2], sys.argv[3]
spec = importlib.util.spec_from_file_location("bld", builder)
bld = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bld)
orig_wrap = bld.wrap
log = []


def wrap(text, width, first, rest):
    res = orig_wrap(text, width, first, rest)
    bad = [ln for ln in res[1:] if bld.opens(ln[len(rest):], rest)]
    for ln in bad:
        body = ln[len(rest):]
        why = "OPENS pattern" if bld.OPENS.match(body) else "column-0 # rule"
        log.append((width, len(res), why, body[:70]))
    return res


bld.wrap = wrap
sys.argv = [builder, src, out, *sys.argv[4:]]
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    bld.main()
seen = set()
for width, nlines, why, body in log:
    key = (width, why, body)
    if key in seen:
        continue
    seen.add(key)
    print(f"width {width} ({nlines} lines): refused by {why}: {body!r}")
print(f"{len(log)} refused wraps logged ({len(seen)} distinct)")
