#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA1/a1_builder_features.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# Edited 2026-11-14 by hand for CodeQL's unused-import, which util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py refuses in a from-import: line 18's `from pathlib import Path`, never read, was deleted; nothing else changed.
"""Fork A1 of Lane 16P-R34A: which of the spec builder's code paths a source spec exercises.

usage (from a scratch root that holds the files): a1_builder_features.py <builder.py> <source spec> <out spec> FILECONST=path ...

Loads the builder as a module, wraps its ``wrap``, ``opens`` and ``grow`` to record, per GROW block: the stop reason,
the width the wrap settled on (a retry narrower than the asked width), whether a maximum end line was given and
whether it bound, the prefix kinds, and the paragraph-end sub-reason; and per SUBLINES block whether a new phrase holds
the two-character ``\\n``. Then runs the builder's own ``main()`` (so the spec it writes is the builder's) and prints a
feature summary. Nothing in the builder's logic is changed: the wrappers call through.
"""
import collections
import importlib.util
import sys

builder, src, out = sys.argv[1], sys.argv[2], sys.argv[3]
spec = importlib.util.spec_from_file_location("bld", builder)
bld = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bld)

feat = collections.Counter()
per_block = []
state = {"widths": [], "opens_true_cont": 0}
orig_wrap, orig_opens, orig_grow = bld.wrap, bld.opens, bld.grow


def wrap(text, width, first, rest):
    state["widths"].append(width)
    return orig_wrap(text, width, first, rest)


def opens(body, rest):
    r = orig_opens(body, rest)
    if r:
        state["opens_true"] = state.get("opens_true", 0) + 1
    return r


def grow(lines, a, b, first, rest, width, pairs, limit, limit_label="next block"):
    state["widths"] = []
    state["opens_true"] = 0
    end, new = orig_grow(lines, a, b, first, rest, width, pairs, limit, limit_label)
    stop = bld.STOPS[-1]
    final_w = state["widths"][-1]
    retried = any(w < width for w in state["widths"])
    sub = ""
    if stop == "paragraph end":
        nxt = lines[end] if end < len(lines) else None
        if nxt is None:
            sub = "eof"
        else:
            body = nxt[len(rest):]
            if not nxt.startswith(rest):
                sub = "next line lacks the rest prefix" + (" (blank)" if not nxt.strip() else "")
            elif not body.strip():
                sub = "blank after prefix"
            elif body[0] == " ":
                sub = "deeper indent"
            elif orig_opens(body, rest):
                sub = "opens a block"
    feat[f"stop: {stop}"] += 1
    if sub:
        feat[f"paragraph end by: {sub}"] += 1
    if retried:
        feat["wrap retried narrower"] += 1
    if limit_label == "max end":
        feat["max end given and binding as the limit"] += 1
    feat[f"prefix first={'q' if first == '> ' else 'n'} rest={'q' if rest == '> ' else 'n'}{' (first != rest)' if first != rest else ''}"] += 1
    if end > b:
        feat["window grew past the asked end"] += 1
    per_block.append((a, b, end, stop, sub, width, final_w, retried, len(pairs)))
    return end, new


bld.wrap, bld.opens, bld.grow = wrap, opens, grow

# the head and body features, read from the source spec as the builder's parse() reads it
for blk in bld.parse(src):
    kind = blk["head"][0]
    feat[f"block kind {kind}"] += 1
    if kind == "GROW" and len(blk["head"]) > 7:
        feat["GROW head with a maximum end line"] += 1
    if any(line.startswith("{{+ ") for line in blk["body"]):
        feat[f"{kind} with a {{{{+ NAME}}}} tail"] += 1
    if kind == "SUBLINES" and any(line.startswith(">>> ") and "\\n" in line for line in blk["body"]):
        feat["SUBLINES with a two-character \\n in a new phrase"] += 1
    if kind == "SUBLINES":
        feat[f"SUBLINES pairs={sum(1 for line in blk['body'] if line.startswith('<<< '))}"] += 0

sys.argv = [builder, src, out, *sys.argv[4:]]
import contextlib
import io

buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    bld.main()
printed = buf.getvalue()
feat["WARNING lines printed"] = printed.count("WARNING")
print(f"== {src}: {len(per_block)} GROW windows")
for a, b, end, stop, sub, width, final_w, retried, npairs in per_block:
    print(f"  {a}-{end} (asked {b}) width {width} settled {final_w}{' RETRIED' if retried else ''} pairs {npairs} stop: {stop}{' / ' + sub if sub else ''}")
print("== features")
for k in sorted(feat):
    print(f"  {feat[k]:3d}  {k}")
