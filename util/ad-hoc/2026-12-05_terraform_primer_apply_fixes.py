"""Apply accepted validator fixes to the Terraform primer, refusing ambiguous or overlapping edits.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-05
Status: ad-hoc -- documentation validation rounds
Related: notes/JUNIPER_2026-12-05_JUNIPER-ECOSYSTEM_TERRAFORM-PRIMER.md (Appendix B)

Validator lanes each write a fixes.json: ``[{"id": "A-01", "old": "...", "new": "..."}]``. A fix is a
proposal, not a verdict, so only the IDs named with --accept are applied, in the order given. Each
``old`` must occur exactly once in the document as it stands when that fix is applied. A fix whose
``old`` text overlaps the ``new`` text of a fix already applied in this run is reported as OVERLAP
and skipped: two lanes' edits meeting in one span is how earlier rounds doubled a heading.

Usage::

    python3 util/ad-hoc/2026-12-05_terraform_primer_apply_fixes.py --doc <primer> \\
        --fixes <laneA>/fixes.json <laneB>/fixes.json --accept A-01 B-03 ... [--dry-run]
    python3 util/ad-hoc/2026-12-05_terraform_primer_apply_fixes.py --fixes ... --list

Exit codes: 0 every accepted fix applied / 1 some fix was skipped (named) / 2 bad input.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def load(paths: list[Path]) -> dict[str, dict]:
    """Map fix id -> fix. A finding with several edits repeats its id; the repeats become id#2, id#3."""
    fixes: dict[str, dict] = {}
    for path in paths:
        for fix in json.loads(path.read_text(encoding="utf-8")):
            key, n = fix["id"], 1
            while key in fixes:
                n += 1
                key = f"{fix['id']}#{n}"
            fixes[key] = fix
    return fixes


def expand(accepted: list[str], fixes: dict[str, dict]) -> list[str]:
    """A bare finding id accepts every edit of that finding, in file order."""
    out: list[str] = []
    for fix_id in accepted:
        matches = [key for key in fixes if key == fix_id or key.startswith(fix_id + "#")] if "#" not in fix_id else [fix_id]
        out.extend(matches or [fix_id])
    return out


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--doc", type=Path, default=Path("notes/JUNIPER_2026-12-05_JUNIPER-ECOSYSTEM_TERRAFORM-PRIMER.md"))
    parser.add_argument("--fixes", type=Path, nargs="+", required=True)
    parser.add_argument("--accept", nargs="*", default=[])
    parser.add_argument("--list", action="store_true", help="print every fix id with the size of its edit, apply nothing")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        fixes = load(args.fixes)
        text = args.doc.read_text(encoding="utf-8")
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"bad input: {exc}", file=sys.stderr)
        return 2
    if args.list:
        for fix_id, fix in fixes.items():
            print(f"{fix_id}: occurs {text.count(fix['old'])}x; {len(fix['old'])} -> {len(fix['new'])} chars")
        return 0
    applied_new: list[str] = []
    skipped: list[str] = []
    args.accept = expand(args.accept, fixes)
    for fix_id in args.accept:
        fix = fixes.get(fix_id)
        if fix is None:
            print(f"SKIP {fix_id}: no such fix")
            skipped.append(fix_id)
            continue
        old, new = fix["old"], fix["new"]
        if any(old in earlier or (len(earlier) > 20 and earlier in old) for earlier in applied_new):
            print(f"OVERLAP {fix_id}: its old text meets an earlier fix's new text; merge it by hand")
            skipped.append(fix_id)
            continue
        count = text.count(old)
        if count != 1:
            print(f"SKIP {fix_id}: old text occurs {count} times")
            skipped.append(fix_id)
            continue
        text = text.replace(old, new)
        applied_new.append(new)
        print(f"APPLIED {fix_id}")
    if not args.dry_run:
        args.doc.write_text(text, encoding="utf-8")
    print(f"{len(args.accept) - len(skipped)} applied, {len(skipped)} skipped{' (dry run)' if args.dry_run else ''}")
    return 1 if skipped else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
