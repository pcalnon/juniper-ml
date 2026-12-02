#!/usr/bin/env python3
"""
Apply validators' exact text fixes (old -> new) to the LMU x equities study's files, in order, all or nothing.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-02
Status: ad-hoc -- investigation (LMU equities skill study, round-2 fixes)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md (Part J.2)

Each fixes file is a JSON list of {"id", "file", "old", "new"}. A fix's "file" is matched to a target by its basename
(``--target BASENAME=PATH``, repeatable); a fix whose file has no target is an error. Every fix must find its old
string exactly once in its target as the target stands after the fixes before it; otherwise nothing is written and the
script exits 1. ``--skip ID`` drops a fix; ``--replace-new ID=FILE`` substitutes FILE's text for a fix's "new". Every
applied, skipped and replaced id is printed. Targets are rewritten in place only when every fix applied.

Usage:
    python3 util/ad-hoc/2026-12-02_lmu_equities_apply_fixes.py --target NOTE.md=tmp/canonical/note.md \
        --target README.md=tmp/canonical/README.md FIXES.json [FIXES.json ...] [--skip ID ...] [--replace-new ID=FILE ...]
"""

from __future__ import annotations

import argparse
import json
import os
import sys


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("fixes", nargs="+")
    ap.add_argument("--target", action="append", required=True, metavar="BASENAME=PATH")
    ap.add_argument("--skip", action="append", default=[])
    ap.add_argument("--replace-new", action="append", default=[], metavar="ID=FILE")
    args = ap.parse_args()
    targets = dict(t.split("=", 1) for t in args.target)
    replace = {}
    for item in args.replace_new:
        fid, path = item.split("=", 1)
        with open(path) as fh:
            replace[fid] = fh.read().rstrip("\n")
    texts = {}
    for base, path in targets.items():
        with open(path) as fh:
            texts[base] = fh.read()
    applied, skipped = [], []
    for fpath in args.fixes:
        with open(fpath) as fh:
            fixes = json.load(fh)
        for fx in fixes:
            fid = fx["id"]
            if fid in args.skip:
                skipped.append(fid)
                continue
            base = os.path.basename(fx["file"])
            if base not in texts:
                print(f"ERROR {fid}: no --target for {base}", file=sys.stderr)
                return 1
            n = texts[base].count(fx["old"])
            if n != 1:
                print(f"ERROR {fid}: its old string occurs {n} time(s) in {base}; nothing written", file=sys.stderr)
                return 1
            new = replace.get(fid, fx["new"])
            texts[base] = texts[base].replace(fx["old"], new, 1)
            applied.append(fid + (" (new replaced)" if fid in replace else ""))
    unused = sorted(set(args.skip) - set(skipped)) + sorted(set(replace) - {a.split(" ")[0] for a in applied})
    if unused:
        print(f"ERROR: --skip / --replace-new names no fix: {unused}", file=sys.stderr)
        return 1
    for base, path in targets.items():
        with open(path, "w") as fh:
            fh.write(texts[base])
    print(f"applied {len(applied)}: {', '.join(applied)}")
    print(f"skipped {len(skipped)}: {', '.join(skipped)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
