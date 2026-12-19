#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 5, Lane 16P-R5A (replay and re-derivation of round 4's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p10_keys_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Check the hand edit to ..._r4_b_p10_precommit_generic.py: KEYS' values unchanged, no detect-private-key marker
whole anywhere in the archived file, and the source's marker count for contrast. Also checks that a renamed global
(the fixer's rename in ..._r4_b_p01_cited_freezes.py) is never read in its source.

Usage: p10_keys_check.py SRC_P10 ARCHIVED_P10 SRC_P01 OLDNAME

The ten markers are built by concatenation so this file never holds one whole (the hook's own list, pre-commit-hooks
detect_private_key.BLACKLIST).
"""
import ast
import sys
from pathlib import Path

MARKERS = [
    b"BEGIN RSA " + b"PRIVATE KEY", b"BEGIN DSA " + b"PRIVATE KEY", b"BEGIN EC " + b"PRIVATE KEY",
    b"BEGIN OPENSSH " + b"PRIVATE KEY", b"BEGIN " + b"PRIVATE KEY", b"PuTTY-User-" + b"Key-File-2",
    b"BEGIN SSH2 ENCRYPTED " + b"PRIVATE KEY", b"BEGIN PGP " + b"PRIVATE KEY BLOCK",
    b"BEGIN ENCRYPTED " + b"PRIVATE KEY", b"BEGIN OpenVPN " + b"Static key V1",
]


def keys_value(path):
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "KEYS" for t in node.targets):
            for sub in ast.walk(node.value):
                if not isinstance(sub, (ast.List, ast.Constant, ast.BinOp, ast.Add, ast.Load)):
                    raise SystemExit(f"unexpected node {type(sub).__name__} in KEYS of {path}")
            return eval(compile(ast.Expression(node.value), str(path), "eval"), {"__builtins__": {}}, {}), node.lineno
    raise SystemExit(f"no KEYS in {path}")


def main():
    src, arch, p01, oldname = sys.argv[1:5]
    v_src, l_src = keys_value(src)
    v_arch, l_arch = keys_value(arch)
    print(f"KEYS source line {l_src}, archived line {l_arch}; {len(v_src)} and {len(v_arch)} values; equal: {v_src == v_arch}")
    print(f"KEYS equals the hook's list (as a set): {set(v_arch) == set(MARKERS)}; same order: {v_arch == MARKERS}")
    for label, p in (("source", src), ("archived", arch)):
        data = Path(p).read_bytes()
        hits = {m.decode(): data.count(m) for m in MARKERS if m in data}
        print(f"{label}: markers whole = {sum(hits.values())} {hits if hits else ''}")
    # the rename: is OLDNAME read anywhere in p01's source?
    tree = ast.parse(Path(p01).read_text(encoding="utf-8"))
    loads = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id == oldname and isinstance(n.ctx, ast.Load)]
    stores = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id == oldname and isinstance(n.ctx, ast.Store)]
    print(f"p01 source: '{oldname}' stored at {stores}, read at {loads}")


if __name__ == "__main__":
    main()
