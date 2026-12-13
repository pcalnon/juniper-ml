#!/usr/bin/env python3
"""Session 8: apply the plan's v0.10 change list (P01 to P05, as the fidelity review patched it) to the plan.

The change list is tmp/reeval-v1_4-review/patched_plan_v0_10.md (lane V14's fixes applied to the drafter's
tmp/reeval/v1_4/plan_v0_10.md). Each "## Pnn" section holds two ```text blocks, the old (v0.9) and the new (v0.10) text;
each old must occur exactly once in the plan as patched so far, and the plan must be v0.9 before. Fill-ins: {DATE},
{V1_4_SHA256}, {V1_4_RECORD}. Usage (from the checkout root): apply_plan_v0_10.py DATE V1_4_SHA256 [--dry-run]
"""

from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path.cwd()
PLAN = ROOT / "notes" / "JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md"
CHANGES = ROOT / "tmp" / "reeval-v1_4-review" / "patched_plan_v0_10.md"
PLAN_V0_9_SHA256 = "c96f244e8146a53c977b43f8f263aa5163613671ab7a86c934c074a40a19ac27"
RECORD = "reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_4_record.md"
EXPECTED = ["P01", "P02", "P03", "P04", "P05"]
# a section ends at the next change heading or the closing list (P05's text blocks hold a "## Appendix A" line)
SECTION = re.compile(r"^## (P\d\d) -- .*?$(.*?)(?=^## (?:P\d\d -- |Considered)|\Z)", re.S | re.M)
BLOCK = re.compile(r"```text\n(.*?)\n```", re.S)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    args = [a for a in sys.argv[1:] if a != "--dry-run"]
    dry = "--dry-run" in sys.argv[1:]
    if len(args) != 2 or len(args[1]) != 64:
        sys.exit(__doc__)
    fill = {"{DATE}": args[0], "{V1_4_SHA256}": args[1], "{V1_4_RECORD}": RECORD}
    plan_bytes = PLAN.read_bytes()
    if sha(plan_bytes) != PLAN_V0_9_SHA256:
        sys.exit(f"the plan is {sha(plan_bytes)}, not v0.9: refusing")
    text = plan_bytes.decode("utf-8")
    changes = CHANGES.read_text(encoding="utf-8")
    found = []
    for m in SECTION.finditer(changes):
        pid, body = m.group(1), m.group(2)
        blocks = BLOCK.findall(body)
        if len(blocks) != 2:
            sys.exit(f"{pid}: {len(blocks)} text blocks, expected 2")
        old, new = blocks
        for key, value in fill.items():
            new = new.replace(key, value)
        if "{" in new and re.search(r"\{[A-Z0-9_]+\}", new):
            sys.exit(f"{pid}: an unfilled fill-in is left")
        k = text.count(old)
        if k != 1:
            sys.exit(f"{pid}: {k} occurrences of its old text")
        text = text.replace(old, new)
        found.append(pid)
    if found != EXPECTED:
        sys.exit(f"sections {found}, expected {EXPECTED}")
    print(f"plan v0.9 {PLAN_V0_9_SHA256[:16]} -> v0.10 {sha(text.encode('utf-8'))[:16]} ({', '.join(found)})")
    if not dry:
        PLAN.write_text(text, encoding="utf-8")
    print("dry run" if dry else "written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
