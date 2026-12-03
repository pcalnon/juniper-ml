#!/usr/bin/env python3
"""
Compare two British-spelling sweep runs file by file, through their manifest.tsv files.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc — investigation (reads two TSV files)
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-28_british_spelling_sweep.py (apply writes manifest.tsv: path, sha256_before,
         sha256_after, conversions); part 4 of the sweep (prompts/, juniper-ml#2762), regenerated on a newer main
         after its reviews: 207 of 209 reviewed files identical

Each part is reviewed on one base and regenerated on current main just before upload. This shows what the
regeneration changed: a file whose sha256 before AND after are equal in both runs is byte-identical to the reviewed
one; any other file is listed (only in one run, or changed, with whether its pre-conversion text moved too), so the
reader re-reads exactly those.

Usage:
    python3 util/ad-hoc/2026-12-03_british_spelling_sweep_manifest_delta.py OLD_MANIFEST NEW_MANIFEST
Exit 0 when the runs agree on every file, 1 otherwise.
"""

from __future__ import annotations

import sys
from pathlib import Path


def load(path: str) -> dict[str, list[str]]:
    rows = [line.split("\t") for line in Path(path).read_text(encoding="utf-8").splitlines()[1:] if line]
    return {row[0]: row[1:] for row in rows}


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.split("Usage:")[1].strip(), file=sys.stderr)
        return 2
    old, new = load(argv[0]), load(argv[1])
    same = [p for p in old if p in new and old[p] == new[p]]
    print(f"old {len(old)} files, new {len(new)} files; identical {len(same)}")
    differ = 0
    for path in sorted(set(old) | set(new)):
        if path not in new:
            print(f"ONLY OLD  {path}")
        elif path not in old:
            print(f"ONLY NEW  {path}  conversions={new[path][2]}")
        elif old[path] != new[path]:
            before = "same before" if old[path][0] == new[path][0] else "BEFORE DIFFERS"
            print(f"CHANGED   {path}  ({before}; conversions {old[path][2]} -> {new[path][2]})")
        else:
            continue
        differ += 1
    return 1 if differ else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
