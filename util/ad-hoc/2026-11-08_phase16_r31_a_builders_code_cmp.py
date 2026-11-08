#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'builders/code_cmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compare the archived spec builders' code with the module docstring dropped (ast.dump), and their full text
without comments, pairwise against round 30's. Run from this directory."""
import ast
import io
import tokenize
from pathlib import Path

HERE = Path(__file__).resolve().parent


def code_tree(p):
    tree = ast.parse(p.read_text(encoding="utf-8"))
    body = tree.body
    if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) and isinstance(body[0].value.value, str):
        body = body[1:]
    return ast.dump(ast.Module(body=body, type_ignores=[]))


def no_comments(p):
    out = []
    for tok in tokenize.generate_tokens(io.StringIO(p.read_text(encoding="utf-8")).readline):
        if tok.type in (tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT):
            continue
        out.append(tok.string)
    return out


names = ["r22", "r24", "r25", "r26", "r27", "r28", "r29", "r30"]
trees = {n: code_tree(HERE / f"{n}.py") for n in names}
for n in names:
    print(f"{n}: code (docstring dropped) == r30's: {trees[n] == trees['r30']}; == r29's: {trees[n] == trees['r29']}")
toks = {n: no_comments(HERE / f"{n}.py") for n in names}
for n in names:
    print(f"{n}: tokens without comments == r30's: {toks[n] == toks['r30']}")
