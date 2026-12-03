#!/usr/bin/env python3
"""
Apply adversarial-review lanes' exact text fixes (old -> new) to one document, in order, reporting every conflict.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, design review rounds)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md (Part 14)

Each fixes file is a JSON list of {"id", "old", "new"} (a "file" key, if present, is ignored: there is one target).
Fixes apply in the order given (files in argument order, entries in list order), each against the document as it
stands after the fixes before it. A fix is APPLIED when its old string occurs exactly once; otherwise it is
NOT-FOUND or MULTIPLE and is skipped (``--strict`` makes any skip an error and writes nothing).

Two lanes' fixes written against the same draft can meet in one span in a way the occurs-once check does not see:
a later fix whose old string lies inside text an earlier fix inserted applies on top of that insertion. Such a fix
is applied but reported as OVERLAP, so a human reads it. ``--skip ID`` drops a fix; ``--replace-new ID=FILE``
substitutes FILE's text for a fix's "new". The output is written to ``--out`` (never in place) and the report to
stdout; the exit status is 0 when every fix applied without OVERLAP, 1 otherwise.

Usage:
    python3 util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py --target DOC.md --out NEW.md FIXES.json [FIXES.json ...]
        [--skip ID ...] [--replace-new ID=FILE ...] [--strict]
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys


def _load(paths: list[str]) -> list[dict]:
    """Load every fix; a finding id used by several entries gets sub-ids ``<id>#1``, ``<id>#2``, ... in file order."""
    fixes: list[dict] = []
    seen: dict[str, int] = {}
    for p in paths:
        data = json.loads(pathlib.Path(p).read_text(encoding="utf-8"))
        if not isinstance(data, list):
            raise SystemExit(f"{p}: expected a JSON list")
        for entry in data:
            if not {"id", "old", "new"} <= set(entry):
                raise SystemExit(f"{p}: entry without id/old/new: {str(entry)[:120]}")
            base = str(entry["id"])
            seen[base] = seen.get(base, 0) + 1
            fixes.append({"id": f"{base}#{seen[base]}", "base": base, "old": entry["old"], "new": entry["new"], "src": p})
    return fixes


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("fixes", nargs="+")
    ap.add_argument("--target", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--skip", action="append", default=[])
    ap.add_argument("--replace-new", action="append", default=[], metavar="ID=FILE")
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()

    text = pathlib.Path(args.target).read_text(encoding="utf-8")
    fixes = _load(args.fixes)
    replace = {}
    for item in args.replace_new:
        fid, _, path = item.partition("=")
        replace[fid] = pathlib.Path(path).read_text(encoding="utf-8")
    ids = {f["id"] for f in fixes}
    bases = {f["base"] for f in fixes}
    unknown = sorted(set(args.skip) - ids - bases) + sorted(set(replace) - ids)
    if unknown:
        raise SystemExit(f"--skip/--replace-new name no fix (use <id> or <id>#<n>; --replace-new takes <id>#<n>): {unknown}")

    inserted: list[str] = []  # the "new" strings applied so far, for the overlap check
    counts = {"APPLIED": 0, "SKIPPED": 0, "NOT-FOUND": 0, "MULTIPLE": 0, "OVERLAP": 0}
    for fix in fixes:
        fid = fix["id"]
        if fid in args.skip or fix["base"] in args.skip:
            counts["SKIPPED"] += 1
            print(f"SKIPPED   {fid}")
            continue
        new = replace.get(fid, fix["new"])
        n = text.count(fix["old"])
        if n != 1:
            status = "NOT-FOUND" if n == 0 else "MULTIPLE"
            counts[status] += 1
            print(f"{status:9s} {fid}  (occurs {n}x)  old[:90]={fix['old'][:90]!r}")
            continue
        overlap = [i for i, ins in enumerate(inserted) if fix["old"] and (fix["old"] in ins or ins in fix["old"]) and ins]
        text = text.replace(fix["old"], new, 1)
        inserted.append(new)
        if overlap:
            counts["OVERLAP"] += 1
            print(f"OVERLAP   {fid}  (its old text meets text an earlier fix inserted; read it)")
        else:
            counts["APPLIED"] += 1
            print(f"APPLIED   {fid}{'  (new replaced)' if fid in replace else ''}")

    failed = counts["NOT-FOUND"] + counts["MULTIPLE"]
    print("SUMMARY " + " ".join(f"{k}={v}" for k, v in counts.items()))
    if args.strict and failed:
        print("strict: nothing written", file=sys.stderr)
        return 1
    pathlib.Path(args.out).write_text(text, encoding="utf-8")
    print(f"wrote {args.out}")
    return 0 if failed == 0 and counts["OVERLAP"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
