#!/usr/bin/env python3
# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-C (records, consistency, conventions and hygiene) (lane 'c').
# Its own probe, copied from the lane's tmpfs scratch path 'check6_symbol_loss.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed, 0 unused import(s), 0 unread global(s) renamed.
"""Approximate the sequence-safety symbol-loss screen for the four modified census instruments: list
top-level and nested def/class names (qualified) in main's version and the freeze's, and report names lost."""
import ast
import os


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


D = os.path.dirname(os.path.abspath(__file__))
pairs = [
    ("main_census_live.py", "changed/util/ad-hoc/2026-10-04_f058_census_v2_live.py"),
    ("main_census_shim.py", "changed/util/ad-hoc/2026-10-04_f058_census_v2_shim.py"),
    ("main_release_trace.py", "changed/util/ad-hoc/2026-10-05_f058_census_v2_release_trace.py"),
    ("main_alias_replay.py", "changed/util/ad-hoc/2026-10-05_f058_watchdog_alias_replay.py"),
]


def symbols(path):
    tree = ast.parse(_p16_read(os.path.join(D, path), encoding="utf-8"))
    out = set()

    def walk(node, prefix):
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                q = prefix + ch.name
                out.add(q)
                walk(ch, q + ".")
            elif isinstance(ch, ast.Assign) and prefix == "":
                for t in ch.targets:
                    if isinstance(t, ast.Name) and t.id.isupper():
                        out.add(t.id)
    walk(tree, "")
    return out


for a, b in pairs:
    sa, sb = symbols(a), symbols(b)
    print(os.path.basename(b), "lost:", sorted(sa - sb), "added:", sorted(sb - sa))
