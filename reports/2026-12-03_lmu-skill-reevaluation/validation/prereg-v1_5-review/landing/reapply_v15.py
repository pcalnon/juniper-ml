#!/usr/bin/env python3
"""Session 9 (third run): re-apply lane V15's fixes, target by target, with the arc's applier (--strict), and compare
each result with the lane's patched copy. Writes under tmp/reeval/s9c/v15_reviewed/ only; edit_scripts.py's reviewed
copy becomes tmp/reeval/s9c/edit_scripts.py (the editor the landing runs). Usage: python3 -B tmp/reeval/s9c/reapply_v15.py
"""

from __future__ import annotations

import hashlib
import json
import subprocess  # nosec B404 -- runs the arc's applier with an argument list
import sys
from pathlib import Path

ROOT = Path.cwd()
V = ROOT / "tmp" / "reeval-v1_5-review"
OUT = ROOT / "tmp" / "reeval" / "s9c" / "v15_reviewed"
TARGETS = {
    "prereg": ("tmp/reeval/v1_5/preregistration_phase1_v1_5_DRAFT.md", "preregistration_phase1_v1_5_REVIEWED.md",
               "patched_preregistration_phase1_v1_5.md"),
    "plan": ("tmp/reeval/v1_5/plan_v0_11.md", "plan_v0_11.md", "patched_plan_v0_11.md"),
    "log_row": ("tmp/reeval/v1_5/log_row.txt", "log_row.txt", "patched_log_row.txt"),
    "changes": ("tmp/reeval/v1_5/CHANGES.md", "CHANGES.md", "patched_CHANGES.md"),
    "version_mentions": ("tmp/reeval/v1_5/version_mentions.txt", "version_mentions.txt", "patched_version_mentions.txt"),
    "edit_scripts": ("tmp/reeval/s9/edit_scripts.py", "edit_scripts.py", "patched_edit_scripts.py"),
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    fixes = json.loads((V / "fixes.json").read_text(encoding="utf-8"))
    bad = 0
    for target, (src, out_name, patched) in TARGETS.items():
        mine = [f for f in fixes if f["target"] == target]
        fx = OUT / f"fixes_{target}.json"
        fx.write_text(json.dumps(mine, indent=1) + "\n", encoding="utf-8")
        out = OUT / out_name
        run = subprocess.run([sys.executable, "-B", "util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py", "--target", src,
                              "--out", str(out.relative_to(ROOT)), str(fx.relative_to(ROOT)), "--strict"],
                             capture_output=True, text=True, check=False)
        same = run.returncode == 0 and sha(out) == sha(V / patched)
        bad += not same
        print(f"{target}: {len(mine)} fixes, applier exit {run.returncode}, {sha(out)[:16]} vs lane {sha(V / patched)[:16]}:"
              f" {'SAME' if same else 'DIFFERENT'}")
        if run.returncode:
            print(run.stdout[-600:], run.stderr[-600:])
    applied = sum(1 for f in fixes if f["target"] in TARGETS)
    print(f"{applied} of {len(fixes)} fixes re-applied; {'all SAME' if not bad else f'{bad} DIFFERENT'}")
    return 1 if bad or applied != len(fixes) else 0


if __name__ == "__main__":
    raise SystemExit(main())
