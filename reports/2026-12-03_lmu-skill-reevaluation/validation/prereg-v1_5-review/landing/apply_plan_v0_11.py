#!/usr/bin/env python3
"""Session 9: apply the plan's v0.11 change list (P01 to P05, as the fidelity review patched it) to the plan.

The change list is tmp/reeval-v1_5-review/patched_plan_v0_11.md (lane V15's fixes applied to the drafter's
tmp/reeval/v1_5/plan_v0_11.md). Each "## Pnn" section holds two ```text blocks, the old (v0.10) and the new (v0.11) text;
each old must occur exactly once in the plan as patched so far, and the plan must be v0.10 before. Fill-ins: {DATE},
{V1_5_SHA256}, {V1_5_RECORD}. Usage (from the checkout root): apply_plan_v0_11.py DATE V1_5_SHA256 [--src FILE] [--dry-run]
Third run (2026-12-13): --src names the change list when the review patched none of it (the drafter's
tmp/reeval/v1_5/plan_v0_11.md); otherwise the lane's patched copy is read, as in tmp/reeval/s9/'s copy.
"""

from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path.cwd()
PLAN = ROOT / "notes" / "JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md"
CHANGES = ROOT / "tmp" / "reeval-v1_5-review" / "patched_plan_v0_11.md"
PLAN_V0_10_SHA256 = "97bf112b7639b8166078c7966b10b560e13022e51f47db94cf291f1940dcfc11"
RECORD = "reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_5_record.md"
EXPECTED = ["P01", "P02", "P03", "P04", "P05"]
# a section ends at the next change heading or the closing list (P05's text blocks hold a "## Appendix A" line)
SECTION = re.compile(r"^## (P\d\d) -- .*?$(.*?)(?=^## (?:P\d\d -- |Considered)|\Z)", re.S | re.M)
BLOCK = re.compile(r"```text\n(.*?)\n```", re.S)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    argv = sys.argv[1:]
    src = CHANGES
    if "--src" in argv:
        src = ROOT / argv[argv.index("--src") + 1]
        del argv[argv.index("--src"):argv.index("--src") + 2]
    args = [a for a in argv if a != "--dry-run"]
    dry = "--dry-run" in argv
    if len(args) != 2 or len(args[1]) != 64:
        sys.exit(__doc__)
    fill = {"{DATE}": args[0], "{V1_5_SHA256}": args[1], "{V1_5_RECORD}": RECORD}
    plan_bytes = PLAN.read_bytes()
    if sha(plan_bytes) != PLAN_V0_10_SHA256:
        sys.exit(f"the plan is {sha(plan_bytes)}, not v0.10: refusing")
    text = plan_bytes.decode("utf-8")
    changes = src.read_text(encoding="utf-8")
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
    print(f"plan v0.10 {PLAN_V0_10_SHA256[:16]} -> v0.11 {sha(text.encode('utf-8'))[:16]} ({', '.join(found)})")
    if not dry:
        PLAN.write_text(text, encoding="utf-8")
    print("dry run" if dry else "written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
