#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA2/a2_narrow_retry.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork A2: why were two of the parent's windows wrapped narrower than their width (134 and 130 of 135)?

For each GROW block named, rebuilds the final window's text (the old lines the built block covers, pairs applied) and
wraps it at the block's width and at each narrower width down to 10 less, printing at each width the continuation
lines that would open a block (the builder's own test: a list marker, a heading, a table row, a quote, a fence, an
HTML start, or, with no indent, a leading '#'), until one width has none.

usage: a2_narrow_retry.py <block number> [...]
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import a2_windows as w  # noqa: E402

src = w.parse_src(HERE / "in" / "r34_pre_spec_src.txt")
built = w.parse_built(HERE / "in" / "r34_pre_spec.txt")
for k in [int(x) for x in sys.argv[1:]]:
    s, t = src[k - 1], built[k - 1]
    const = s["head"][1]
    a = int(s["head"][2])
    first, rest, width = w.pre(s["head"][4]), w.pre(s["head"][5]), int(s["head"][6])
    old = t["old"]
    text = " ".join([old[0][len(first):].strip()] + [x[len(rest):].strip() for x in old[1:]])
    for po, pn in s["pairs"]:
        text = text.replace(po, pn, 1)
    print(f"[{k}] {const} {a}-{a + len(old) - 1}, width {width}")
    for wd in range(width, width - 11, -1):
        out = w.wrap(w.toks(text), wd, first, rest)
        offenders = [(i + 1, x[:50]) for i, x in enumerate(out) if i and (w.OPEN.match(x[len(rest):]) or (not rest and x.startswith("#")))]
        print(f"   width {wd}: {len(out)} lines, block-opening continuation lines: {offenders}")
        if not offenders:
            print(f"   -> first clean width {wd}; equals the built new lines: {out == t['new']}")
            break
