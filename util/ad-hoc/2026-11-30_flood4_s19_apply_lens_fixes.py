#!/usr/bin/env python3
"""
Apply validator fix sets ({id, file, old, new}) to a frozen tree, in order, across any number of files.

Project: juniper-ml
Sub-Project: ad-hoc tooling (Cursor flood-4 disposition, session 19)
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc -- merges ruling 50's two lens fix sets (val/r50-claims/fixes.json, then val/r50-code/fixes.json)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-24_flood4_s11_apply_fixes.py (the record-and-changelog form of the same idea)

Why
---
Two validators write their fixes against the same frozen draft, so the second set can name text the first set has already
changed. Applied blindly, such a fix lands twice or nowhere. Here each fix must match exactly once in the text as it
stands after every fix before it. With ``--lenient`` a fix that does not is skipped and listed, to be merged by hand.

What it does
------------
Reads each file from ``--tree`` the first time a fix names it, applies the fixes of each FIXES.json in the order given,
and writes every file it changed to ``--out`` at the same relative path (the tree is never modified). ``--skip ID`` drops
a fix. Prints one line per fix (APPLIED / SKIPPED with the match count) and exits 0, or 1 when a fix fails without
``--lenient``.

Usage
-----
    python3 util/ad-hoc/2026-11-30_flood4_s19_apply_lens_fixes.py --tree DIR --out DIR [--lenient] [--skip ID ...] FIXES.json [FIXES.json ...]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--tree", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--lenient", action="store_true")
    ap.add_argument("--skip", action="append", default=[])
    ap.add_argument("fixes", nargs="+", type=Path)
    args = ap.parse_args()
    texts: dict[str, str] = {}
    skipped: list[str] = []
    for fixes_path in args.fixes:
        for fix in json.loads(fixes_path.read_text(encoding="utf-8")):
            fid, rel, old, new = fix["id"], fix.get("file") or fix.get("target"), fix["old"], fix["new"]
            if fid in args.skip:
                print(f"SKIP-BY-REQUEST {fid} {rel}")
                continue
            if rel not in texts:
                texts[rel] = (args.tree / rel).read_text(encoding="utf-8")
            count = texts[rel].count(old)
            if count == 1:
                texts[rel] = texts[rel].replace(old, new, 1)
                print(f"APPLIED {fid} {rel}")
            elif args.lenient:
                skipped.append(fid)
                print(f"SKIPPED {fid} {rel} (old text occurs {count} times)")
            else:
                print(f"FAILED {fid} {rel} (old text occurs {count} times)")
                return 1
    for rel, text in texts.items():
        dest = args.out / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text, encoding="utf-8")
    print(f"wrote {len(texts)} files to {args.out}; skipped: {skipped or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
