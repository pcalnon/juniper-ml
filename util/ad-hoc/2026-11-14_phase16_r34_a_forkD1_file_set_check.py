#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkD1/file_set_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork D1 (Lane 16P-R34A): the file set of a round's build tool against the pass it built.

usage: file_set_check.py <build tool .py> <pass .py> [<template_mid_consts.txt>]

By ast (nothing is imported or run): the build tool's FILES list (CONST=path entries, f-strings resolved with its D),
the pass's module-level path constants, and how many SUBS entries name each constant. Prints the three sets and
whether they are equal, and each constant's use count.
"""
import ast
import re
import sys
from pathlib import Path


def build_files(path):
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    env = {}
    files = None
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                env[name] = node.value.value
            if name == "FILES":
                files = []
                for elt in node.value.elts:
                    if isinstance(elt, ast.Constant):
                        files.append(elt.value)
                    elif isinstance(elt, ast.JoinedStr):
                        s = ""
                        for part in elt.values:
                            if isinstance(part, ast.Constant):
                                s += part.value
                            else:
                                s += env[part.value.id]
                        files.append(s)
    return dict(f.split("=", 1) for f in files)


def pass_consts(path):
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    consts, uses = {}, {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str) and node.value.value.endswith(".md"):
                consts[name] = node.value.value
            if name == "SUBS":
                for elt in node.value.elts:
                    first = elt.elts[0]
                    uses[first.id] = uses.get(first.id, 0) + 1
    return consts, uses


def main():
    bf = build_files(sys.argv[1])
    pc, uses = pass_consts(sys.argv[2])
    print(f"build tool FILES: {len(bf)}: {sorted(bf)}")
    print(f"pass constants  : {len(pc)}: {sorted(pc)}")
    print("FILES == pass constants (names and paths):", bf == pc)
    print("uses in SUBS:", {k: uses.get(k, 0) for k in pc}, "total", sum(uses.values()))
    print("every constant used:", all(uses.get(k, 0) > 0 for k in pc), "; SUBS names only declared constants:", set(uses) <= set(pc))
    if len(sys.argv) > 3:
        mid = Path(sys.argv[3]).read_text(encoding="utf-8")
        mc = dict(re.findall(r'^(\w+) = "([^"]+)"', mid, flags=re.M))
        print(f"template_mid_consts: {len(mc)} constants; equal to FILES: {mc == bf}")


if __name__ == "__main__":
    main()
