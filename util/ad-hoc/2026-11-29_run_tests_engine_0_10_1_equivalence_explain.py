#!/usr/bin/env python3
"""
Explain every line the run_tests 0.10.1 engine changes in the converted repos' captures, by the fix that changes it.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-29
Status: ad-hoc -- the run_tests engine 0.10.1 fixes (juniper_ci_tools.run_tests; reports/2026-11-29_run-tests-engine-gap-survey/findings.txt)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-29_run_tests_engine_0_10_1_equivalence_driver.py (writes the captures this reads);
         util/ad-hoc/2026-11-26_run_tests_engine_equivalence.py (its ``compare`` prints the raw differences)

Why: ``compare`` says which cases differ and prints the lines; a reader then has to decide, line by line, whether each
one is a fix or a regression. This makes the decision mechanical and repeatable. For each repo and case it diffs
``WORK/before_<key>/<case>.txt`` against ``WORK/<label>_<key>/<case>.txt`` and gives every removed (-) or added (+) line
to the first rule that claims it. A rule is a fix's name, the repo it applies to, and a regex the line must match. A
line no rule claims is UNEXPLAINED, and the exit code is 1 when there is one. The rules are the ones the PR's
equivalence section states; a new kind of difference must get a rule here, with its reason, before it can be called
expected.

Usage::

    python3 util/ad-hoc/2026-11-29_run_tests_engine_0_10_1_equivalence_explain.py --work tmp/eq [--label after]
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from collections import Counter
from pathlib import Path

KEYS = ("ml", "dc", "rec", "cc", "cw")

# (fix, repo key, side, regex): the line on that side ("-" before, "+" after) that the fix changes.
RULES = [
    # G20: juniper-ml's step lanes (unittest, bash) now run with ci.yml's workflow env: PYTHON_TEST_VERSION=3.12.
    ("G20 step-lane env", "ml", "-", r"\s+\$ \(cd \. && (?!PYTHON_TEST_VERSION=)\S+.*"),
    ("G20 step-lane env", "ml", "+", r"\s+\$ \(cd \. && PYTHON_TEST_VERSION=3\.12 .*"),
    # G5a: the worker's torch==${TORCH_VERSION} pair is unchecked, not missing, and left out of the install command.
    ("G5a unchecked requirement", "cw", "-", r"\s+missing: torch==\$\{TORCH_VERSION\}(\+cpu)?"),
    ("G5a unchecked requirement", "cw", "+", r"\s+unchecked: torch==\$\{TORCH_VERSION\}(\+cpu)? -- it names \$\{TORCH_VERSION\}, a value only CI knows"),
    ("G5a unchecked requirement", "cw", "-", r"\s+WARN\s+unit-tests: juniper_cascor_worker from this checkout; \d+ of 14 requirements satisfied"),
    ("G5a unchecked requirement", "cw", "+", r"\s+WARN\s+unit-tests: juniper_cascor_worker from this checkout; \d+ of 12 requirements satisfied; 2 not checked"),
    ("G5a unchecked requirement", "cw", "-", r"\s+install: .* -m pip install 'torch==\$\{TORCH_VERSION\}' 'torch==\$\{TORCH_VERSION\}\+cpu' .*"),
    ("G5a unchecked requirement", "cw", "+", r"\s+install: (?!.*TORCH_VERSION).* -m pip install 'numpy>=1\.24\.0' .*"),
    # G11: recurrence's app [test] extra names juniper-recurrence[observability]; its requirement is now checked.
    ("G11 self-referencing extra", "rec", "-", r"\s+WARN\s+(app|bench): .*; \d+ of (13|15) requirements satisfied"),
    ("G11 self-referencing extra", "rec", "+", r"\s+WARN\s+(app|bench): .*; \d+ of (14|16) requirements satisfied"),
    ("G11 self-referencing extra", "rec", "+", r"\s+missing: juniper-observability\[prometheus\]>=0\.4\.1,<0\.5\.0"),
    ("G11 self-referencing extra", "rec", "-", r"\s+install: (?!.*juniper-observability).* -m pip install .*'httpx>=0\.27'.*"),
    ("G11 self-referencing extra", "rec", "+", r"\s+install: .* -m pip install .*'httpx>=0\.27'.* 'juniper-observability\[prometheus\]>=0\.4\.1,<0\.5\.0'"),
]


# A rule that inserts text is checked exactly as well: undoing the insertion in every after line must give the before
# text, line for line, so the loose "-" pattern above cannot hide another change in the same lines.
UNDO = {"ml": ("&& PYTHON_TEST_VERSION=3.12 ", "&& ")}


def explain(before: list[str], after: list[str], key: str) -> tuple[Counter, list[str]]:
    claimed: Counter = Counter()
    unexplained: list[str] = []
    for line in difflib.unified_diff(before, after, "before", "after", n=0, lineterm=""):
        if line.startswith(("---", "+++", "@@")):
            continue
        side, text = line[0], line[1:]
        rule = next((fix for fix, repo, rule_side, pattern in RULES if repo == key and rule_side == side and re.fullmatch(pattern, text)), None)
        if rule is None:
            unexplained.append(line)
        else:
            claimed[(rule, side)] += 1
    return claimed, unexplained


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--work", required=True, type=Path)
    parser.add_argument("--label", default="after")
    args = parser.parse_args()
    total_unexplained = 0
    for key in KEYS:
        before_dir, after_dir = args.work / f"before_{key}", args.work / f"{args.label}_{key}"
        names = sorted({path.name for path in before_dir.glob("*.txt")} | {path.name for path in after_dir.glob("*.txt")})
        totals: Counter = Counter()
        differing = 0
        for name in names:
            before = (before_dir / name).read_text(encoding="utf-8").splitlines() if (before_dir / name).is_file() else ["(missing)"]
            after = (after_dir / name).read_text(encoding="utf-8").splitlines() if (after_dir / name).is_file() else ["(missing)"]
            if before == after:
                continue
            differing += 1
            claimed, unexplained = explain(before, after, key)
            if key in UNDO and [line.replace(*UNDO[key]) for line in after] != before:
                unexplained.append(f"? {name}: undoing {UNDO[key][0]!r} does not give the before text")
            totals.update(claimed)
            for line in unexplained:
                print(f"UNEXPLAINED {key} {name}: {line[:300]}")
            total_unexplained += len(unexplained)
            print(f"  {key} {name}: " + ", ".join(f"{fix} {side}{count}" for (fix, side), count in sorted(claimed.items())) + (f", {len(unexplained)} unexplained" if unexplained else ""))
        summary = "; ".join(f"{fix} {side}{count}" for (fix, side), count in sorted(totals.items())) or "no difference"
        print(f"{key}: {len(names) - differing} of {len(names)} cases identical; {summary}")
    print(f"unexplained lines: {total_unexplained}")
    return 1 if total_unexplained else 0


if __name__ == "__main__":
    sys.exit(main())
