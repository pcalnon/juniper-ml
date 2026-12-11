#!/usr/bin/env python3
"""
Lane V13: apply fixes.json, in order, to copies of its targets in this directory, and report each copy's sha256.

Project: juniper-ml
Sub-Project: LMU skill-study reevaluation arc (lane V13, fidelity review of pre-registration v1.3)
Author: Paul Calnon
Created: 2026-12-11
Status: ad-hoc -- review scratch (tmp/reeval-v1_3-review/); the originals are read only
Retire when: RETAINED
Related: tmp/reeval-v1_3-review/fixes.json; reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_2-review/lane-V12/build_fixes.py (the model)

Each fix's old text must occur exactly once in its target as patched so far, or nothing is written. Copies:
patched_preregistration_phase1_v1_3.md (first), then one per other target a fix names (patched_plan_v0_9.md,
patched_log_row.txt, patched_CHANGES.md, patched_version_mentions.txt, and patched_edit_scripts.py or
patched_note_pin_edits.py only if a fix targets them).
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
V13 = ROOT / "tmp" / "reeval" / "v1_3"
S7 = ROOT / "tmp" / "reeval" / "s7"
TARGETS = {
    "prereg": (V13 / "preregistration_phase1_v1_3_DRAFT.md", "patched_preregistration_phase1_v1_3.md"),
    "plan": (V13 / "plan_v0_9.md", "patched_plan_v0_9.md"),
    "log_row": (V13 / "log_row.txt", "patched_log_row.txt"),
    "changes": (V13 / "CHANGES.md", "patched_CHANGES.md"),
    "version_mentions": (V13 / "version_mentions.txt", "patched_version_mentions.txt"),
    "edit_scripts": (S7 / "edit_scripts.py", "patched_edit_scripts.py"),
    "note_pin_edits": (S7 / "note_pin_edits.py", "patched_note_pin_edits.py"),
}


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main() -> int:
    fixes = json.loads((HERE / "fixes.json").read_text(encoding="utf-8"))
    texts = {name: path.read_text(encoding="utf-8") for name, (path, _) in TARGETS.items()}
    originals = dict(texts)
    used: list[str] = []
    for fix in fixes:
        name = fix["target"]
        if name not in TARGETS:
            sys.exit(f"{fix['id']}: unknown target {name}")
        count = texts[name].count(fix["old"])
        if count != 1:
            sys.exit(f"{fix['id']}: old occurs {count}x in {name}; nothing written")
        texts[name] = texts[name].replace(fix["old"], fix["new"], 1)
        if name not in used:
            used.append(name)
    order = ["prereg"] + [n for n in used if n != "prereg"]
    for name in order:
        _, copy_name = TARGETS[name]
        (HERE / copy_name).write_text(texts[name], encoding="utf-8")
        n_fixes = sum(1 for f in fixes if f["target"] == name)
        print(f"{copy_name} {sha(texts[name])} ({n_fixes} fixes; original {sha(originals[name])})")
    for name in TARGETS:
        if name not in used:
            print(f"{name}: no fix (original {sha(originals[name])})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
