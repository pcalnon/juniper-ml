#!/usr/bin/env python3
"""Session 4: apply the plan's v0.7 (tmp/reeval/v1_1/plan_v0_7_REVIEWED.md: P01 to P06 and P08 to P12) to the plan.

Each "Replace ```text OLD``` with ```text NEW```" block must find OLD exactly once; P11's block is inserted after Part
14.5's last paragraph, before the rule that ends Part 14. P11's fill-ins: <date>, <v1.1 sha256>, <record path>.
Usage (from the checkout root): apply_plan_v0_7.py [--dry-run]
"""

from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path.cwd()
PLAN = ROOT / "notes" / "JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md"
CHANGES = ROOT / "tmp" / "reeval" / "v1_1" / "plan_v0_7_REVIEWED.md"
PLAN_V0_6_SHA256 = "b6e5b82e013da865b6f6adafd684a60597e7a497ce64fd320336baf66f154d3f"
CHANGES_SHA256 = "b56be09867b2c0d8c48ed7c6318bbff98d8413848f1beb5535209f3609edb505"
FILL = {
    "<date>": "2026-12-07",
    "<v1.1 sha256>": "705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d",
    "<record path>": "reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_1_record.md",
}
P11_ANCHOR = "the Overtoad's ratification; nothing is read against it until then.\n"
EXPECTED = ["P01", "P02", "P03", "P04", "P05", "P06", "P08", "P09", "P10", "P11", "P12"]
BLOCK = re.compile(r"```text\n(.*?)\n```", re.S)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    if sha(PLAN.read_bytes()) != PLAN_V0_6_SHA256 or sha(CHANGES.read_bytes()) != CHANGES_SHA256:
        sys.exit("the plan or the change list is not the reviewed one")
    plan = PLAN.read_text(encoding="utf-8")
    sections = re.split(r"^## (P\d\d) -- .*$", CHANGES.read_text(encoding="utf-8"), flags=re.M)
    found = {sections[i]: sections[i + 1] for i in range(1, len(sections), 2)}
    if sorted(found) != EXPECTED:
        sys.exit(f"sections found: {sorted(found)}")
    for pid in EXPECTED:
        blocks = BLOCK.findall(found[pid])
        if pid == "P11":
            (new,) = blocks
            for key, value in FILL.items():
                if new.count(key) != 1:
                    sys.exit(f"P11: {key} occurs {new.count(key)} times")
                new = new.replace(key, value)
            if "<" in new and re.search(r"<[a-z][^>]*>", new):
                sys.exit("P11: a fill-in is left")
            if plan.count(P11_ANCHOR) != 1:
                sys.exit("P11: anchor not unique")
            plan = plan.replace(P11_ANCHOR, P11_ANCHOR + "\n" + new + "\n")
            print(f"{pid}: inserted {len(new.splitlines())} lines after Part 14.5")
            continue
        old, new = blocks
        n = plan.count(old)
        if n != 1:
            sys.exit(f"{pid}: {n} occurrences of the old text")
        plan = plan.replace(old, new)
        print(f"{pid}: replaced ({len(old)} -> {len(new)} chars)")
    print(f"plan v0.7 sha256 {sha(plan.encode('utf-8'))}")
    if "--dry-run" not in sys.argv:
        PLAN.write_text(plan, encoding="utf-8")
        print("written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
