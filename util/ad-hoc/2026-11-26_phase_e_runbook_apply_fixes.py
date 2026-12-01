"""
Apply validation lanes' exact-text fixes (old -> new) to one document, in order, and report every miss.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-11-26
Status: ad-hoc — one-off (the Phase E backup runbook's validation rounds)
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_BACKUP-PHASE-E-RUNBOOK.md (the document the fixes go into);
    tmp/phase-e/val-r<N>/lane-<x>/fixes.json (the lanes' fixes, in the worktree that ran the round)

Each fixes file is a JSON list of {"id", "old", "new"} objects (any other key is ignored). The fixes are applied in the
order given, file after file, each to the text as it stands after the fixes before it. A fix's "old" must occur exactly
once at that point. Without --lenient, any miss (no occurrence, or more than one) writes nothing and exits 1. With
--lenient, a fix whose "old" is absent is reported and skipped (a fix an earlier one already covered, typically), but a
fix whose "old" occurs more than once still stops the run. --skip ID drops every fix carrying that id. A fix whose "old"
lies inside the "new" text of a fix applied before it is applied but reported as OVERLAP: two lanes aimed at one span, and
the later one edits the earlier one's output (on 2026-11-26 this doubled the §1 heading). The input is never modified:
the result goes to --out, and the sha256 of both is printed. A fix may carry a "target" key naming another document:
without --target only fixes with no "target" apply, and with --target NAME only those whose "target" is NAME.

Usage:
    python3 util/ad-hoc/2026-11-26_phase_e_runbook_apply_fixes.py --in IN.md --out OUT.md FIXES.json [FIXES.json ...]
        [--skip ID ...] [--lenient]

Exit: 0 written; 1 a miss stopped the run (nothing written); 2 usage or an unreadable input.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def _load(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError(f"{path}: not a JSON list")
    for i, fix in enumerate(data):
        if not isinstance(fix, dict) or not isinstance(fix.get("old"), str) or not isinstance(fix.get("new"), str):
            raise ValueError(f"{path}: entry {i} lacks a string 'old' and 'new'")
        if not fix["old"]:
            raise ValueError(f"{path}: entry {i} has an empty 'old'")
    return data


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().split("\n", 1)[0])
    parser.add_argument("--in", dest="src", required=True, help="the document to fix (read only)")
    parser.add_argument("--out", required=True, help="where the fixed document is written")
    parser.add_argument("--skip", action="append", default=[], help="drop every fix with this id (repeatable)")
    parser.add_argument("--lenient", action="store_true", help="skip a fix whose old text is absent instead of stopping")
    parser.add_argument("--target", help="apply only the fixes whose 'target' key equals this; without it, only those with no 'target'")
    parser.add_argument("fixes", nargs="+", help="fixes.json files, applied in the order given")
    args = parser.parse_args(argv)

    src, out = Path(args.src), Path(args.out)
    if src.resolve() == out.resolve():
        print("refused: --out must differ from --in", file=sys.stderr)
        return 2
    try:
        text = src.read_text(encoding="utf-8")
        batches = [(Path(p), _load(Path(p))) for p in args.fixes]
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    skip = set(args.skip)
    applied, skipped, absent, multiple, overlaps = 0, 0, [], [], []
    done: list[tuple[str, str]] = []  # (id, new text) of every fix applied so far
    print(f"in  {src} sha256 {_sha(text)}…")
    for path, fixes in batches:
        for fix in fixes:
            fid = str(fix.get("id", "?"))
            if fix.get("target") != args.target:
                continue  # a fix aimed at another document (see --target)
            if fid in skip:
                skipped += 1
                print(f"skip  {fid} ({path.name}, --skip)")
                continue
            count = text.count(fix["old"])
            if count == 1:
                # An old text that sits inside an earlier fix's new text matches the earlier fix's OUTPUT: the two lanes
                # targeted the same span, and applying this one edits the other's result (a doubled heading, typically).
                hits = [prev for prev, new in done if fix["old"] in new]
                if hits:
                    overlaps.append(f"{fid} ({path.name}) inside {', '.join(hits)}")
                    print(f"OVERLAP {fid} ({path.name}): its old text lies inside the new text of {', '.join(hits)} -- applied; check it")
                text = text.replace(fix["old"], fix["new"], 1)
                done.append((fid, fix["new"]))
                applied += 1
                print(f"ok    {fid} ({path.name})")
            elif count == 0:
                absent.append(f"{fid} ({path.name})")
                print(f"ABSENT {fid} ({path.name}): old text not found{' -- skipped (--lenient)' if args.lenient else ''}")
            else:
                multiple.append(f"{fid} ({path.name})")
                print(f"MULTIPLE {fid} ({path.name}): old text occurs {count} times")

    print(f"summary: {applied} applied, {skipped} skipped by id, {len(absent)} absent, {len(multiple)} multiple, {len(overlaps)} overlapping")
    if multiple or (absent and not args.lenient):
        print("nothing written", file=sys.stderr)
        return 1
    out.write_text(text, encoding="utf-8")
    print(f"out {out} sha256 {_sha(text)}…")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
