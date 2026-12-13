#!/usr/bin/env python3
"""Session 7: apply lane P7's pre-push fixes (tmp/reeval/s7/prepush/fixes.json) to the live files, one target at a time.

Adapted from tmp/reeval/s6/apply_prepush_fixes.py. The fixes as applied (any orchestrator change to a fix is made in
OVERRIDES below and recorded) are written to tmp/reeval/s7/prepush_fixes_applied.json. Each target's own fixes (split
into tmp/reeval/s7/prepush_apply/<path with "/" as "__">.fixes.json) go through the arc's applier in strict mode
(util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py --strict) into tmp/reeval/s7/prepush_apply/; the live files are
replaced only after every target has passed. Fixes listed in SKIP are not applied (each with its reason, recorded).
Usage (from the checkout root):
    python3 -B tmp/reeval/s7/apply_prepush_fixes.py [--dry-run]
"""

from __future__ import annotations

import json
import shutil
import subprocess  # nosec B404 -- runs this checkout's own applier with an argument list
import sys
from pathlib import Path

ROOT = Path.cwd()
SRC = ROOT / "tmp" / "reeval" / "s7" / "prepush" / "fixes.json"
MINE = ROOT / "tmp" / "reeval" / "s7" / "prepush_fixes_applied.json"
OUT = ROOT / "tmp" / "reeval" / "s7" / "prepush_apply"
APPLIER = ROOT / "util" / "ad-hoc" / "2026-12-03_lmu_reeval_apply_fixes.py"
# id -> (old substring of the fix's new text, replacement), each applied once
OVERRIDES: dict[str, list[tuple[str, str]]] = {}
# id -> reason
SKIP: dict[str, str] = {}


def main() -> int:
    dry = "--dry-run" in sys.argv[1:]
    fixes = json.loads(SRC.read_text(encoding="utf-8"))
    for fix in fixes:
        for old, new in OVERRIDES.get(fix["id"], []):
            if fix["new"].count(old) != 1:
                sys.exit(f"{fix['id']}: its new text moved")
            fix["new"] = fix["new"].replace(old, new)
        if fix["id"] in SKIP:
            fix["skipped"] = SKIP[fix["id"]]
    MINE.write_text(json.dumps(fixes, indent=1) + "\n", encoding="utf-8")
    todo = [f for f in fixes if "skipped" not in f]
    targets = sorted({f["file"] for f in todo})
    OUT.mkdir(parents=True, exist_ok=True)
    for target in targets:
        stem = target.replace("/", "__")
        part = OUT / (stem + ".fixes.json")
        part.write_text(json.dumps([f for f in todo if f["file"] == target], indent=1) + "\n", encoding="utf-8")
        proc = subprocess.run([sys.executable, "-B", str(APPLIER), "--target", target, "--out", str(OUT / stem), "--strict", str(part)],  # nosec B603
                              cwd=ROOT, capture_output=True, text=True, check=False)
        print(f"{target}: rc {proc.returncode}; {(proc.stdout + proc.stderr).strip().splitlines()[-1:]}")
        if proc.returncode != 0:
            sys.exit("the applier refused: nothing replaced")
    if not dry:
        for target in targets:
            shutil.copyfile(OUT / target.replace("/", "__"), ROOT / target)
    print(f"{len(todo)} fixes over {len(targets)} files {'checked (dry run)' if dry else 'applied'}; {len(fixes) - len(todo)} skipped")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
