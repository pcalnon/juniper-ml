#!/usr/bin/env python3
"""Session 8: apply lane P8's pre-push fixes (tmp/reeval/s8/prepush/fixes_<target>.json, one target each) with the arc's
applier in --strict mode, to a copy under tmp/reeval/s8/prepush_apply/, then over the live file; records each file's
sha256 before and after in tmp/reeval/s8/prepush_fixes_applied.json. Usage (from the checkout root):
    python3 -B tmp/reeval/s8/apply_prepush_fixes.py [--dry-run]
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path.cwd()
P = ROOT / "tmp" / "reeval" / "s8" / "prepush"
OUT = ROOT / "tmp" / "reeval" / "s8" / "prepush_apply"
APPLIER = ROOT / "util" / "ad-hoc" / "2026-12-03_lmu_reeval_apply_fixes.py"
TARGETS = {
    "fixes_prereg_v1_4_record.json": "reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_4_record.md",
    "fixes_preregistration_phase1_log.json": "reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md",
    "fixes_commit_body.json": "tmp/reeval/s8/commit_body.txt",
    "fixes_commit_message_full.json": "tmp/reeval/s8/commit_message_full.txt",
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    dry = "--dry-run" in sys.argv[1:]
    OUT.mkdir(parents=True, exist_ok=True)
    record = []
    for fixes, rel in TARGETS.items():
        live = ROOT / rel
        out = OUT / Path(rel).name
        proc = subprocess.run([sys.executable, "-B", str(APPLIER), "--target", str(live), "--out", str(out), str(P / fixes), "--strict"],
                              cwd=ROOT, capture_output=True, text=True)
        print(proc.stdout.strip().splitlines()[-2] if proc.stdout.strip() else proc.stderr.strip())
        if proc.returncode != 0:
            sys.exit(f"{fixes}: applier rc {proc.returncode}: {proc.stderr.strip()[:300]}")
        ids = [f["id"] for f in json.loads((P / fixes).read_text(encoding="utf-8"))]
        record.append({"fixes": fixes, "ids": ids, "file": rel, "before": sha(live), "after": sha(out)})
        if not dry:
            shutil.copyfile(out, live)
    if not dry:
        (ROOT / "tmp" / "reeval" / "s8" / "prepush_fixes_applied.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    for r in record:
        print(f"{r['file']}: {', '.join(r['ids'])} {r['before'][:12]} -> {r['after'][:12]}")
    print("dry run" if dry else "applied")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
