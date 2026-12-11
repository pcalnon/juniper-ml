#!/usr/bin/env python3
"""Session 6: apply lane P6's pre-push fixes (tmp/reeval/s6/prepush/fixes.json) to the live files, one target at a time.

One orchestrator change to P6-2's new text ("its bytes fixed at" -> "installed there at": 21:43:52Z is the install's
time; the reviewed bytes date from 21:41:17Z), written to tmp/reeval/s6/prepush_fixes_applied.json. Each target's own fixes (split into tmp/reeval/s6/prepush_apply/<name>.fixes.json) go
through the arc's applier in strict mode (util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py --strict) into
tmp/reeval/s6/prepush_apply/, and only then replaces the live file. Usage (from the checkout root):
    python3 -B tmp/reeval/s6/apply_prepush_fixes.py [--dry-run]
"""

from __future__ import annotations

import json
import shutil
import subprocess  # nosec B404 -- runs this checkout's own applier with an argument list
import sys
from pathlib import Path

ROOT = Path.cwd()
SRC = ROOT / "tmp" / "reeval" / "s6" / "prepush" / "fixes.json"
MINE = ROOT / "tmp" / "reeval" / "s6" / "prepush_fixes_applied.json"
OUT = ROOT / "tmp" / "reeval" / "s6" / "prepush_apply"
APPLIER = ROOT / "util" / "ad-hoc" / "2026-12-03_lmu_reeval_apply_fixes.py"


def main() -> int:
    dry = "--dry-run" in sys.argv[1:]
    fixes = json.loads(SRC.read_text(encoding="utf-8"))
    for fix in fixes:
        if fix["id"] == "P6-2":
            if fix["new"].count("(its bytes fixed at 2026-12-09T21:43:52Z)") != 1:
                sys.exit("P6-2's text moved")
            fix["new"] = fix["new"].replace("(its bytes fixed at 2026-12-09T21:43:52Z)", "(installed there at 2026-12-09T21:43:52Z)")
    MINE.write_text(json.dumps(fixes, indent=1) + "\n", encoding="utf-8")
    targets = sorted({f["file"] for f in fixes})
    OUT.mkdir(parents=True, exist_ok=True)
    for target in targets:
        out = OUT / Path(target).name
        part = OUT / (Path(target).name + ".fixes.json")
        part.write_text(json.dumps([f for f in fixes if f["file"] == target], indent=1) + "\n", encoding="utf-8")
        proc = subprocess.run([sys.executable, "-B", str(APPLIER), "--target", target, "--out", str(out), "--strict", str(part)],  # nosec B603
                              cwd=ROOT, capture_output=True, text=True, check=False)
        print(f"{target}: rc {proc.returncode}; {(proc.stdout + proc.stderr).strip().splitlines()[-1:]}")
        if proc.returncode != 0:
            sys.exit("the applier refused: nothing replaced")
    if not dry:
        for target in targets:
            shutil.copyfile(OUT / Path(target).name, ROOT / target)
    print(f"{len(fixes)} fixes over {len(targets)} files {'checked (dry run)' if dry else 'applied'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
