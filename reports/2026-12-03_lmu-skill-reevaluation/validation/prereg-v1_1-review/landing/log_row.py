#!/usr/bin/env python3
"""Session 4: append pre-registration v1.1's row to its log, from the drafted row at the end of the drafter's
CHANGES.md, with the landing fill-ins. Refuses if a fill-in is left or the row is already there.
Usage (from the checkout root): log_row.py [--dry-run]"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path.cwd()
CHANGES = ROOT / "tmp" / "reeval" / "v1_1" / "CHANGES.md"
LOG = ROOT / "reports" / "2026-12-03_lmu-skill-reevaluation" / "preregistration_phase1_log.md"
SHA = "705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d"
FILL = {
    "<UTC of the push>": "2026-12-07 (push)",
    "<record path>": "`validation/prereg_v1_1_record.md`, its files in `validation/prereg-v1_1-review/`",
    "<v1.1 sha256>": SHA,
}
EDITS = [
    # the scripts: re-grepped at landing, and each one's own check proven
    ("The scripts that held v1.0's sha256 (13 at drafting: `tmp/reeval/v1_1/script_constants.txt`) hold v1.1's from the same pull request (PR-0.3).",
     "The scripts that held v1.0's sha256 (13, re-grepped at landing) hold v1.1's from the same pull request (PR-0.3), and each one's own check accepts v1.1 and refuses v1.0 (`validation/prereg-v1_1-review/landing/prove_checks.json`); the outputs they wrote before it keep v1.0's, as computed (PR-8.1)."),
    # the moved numbers: the archived copy, not the scratch path
    ("(`tmp/reeval/v1_1/numbers.json`)", "(`validation/prereg-v1_1-review/drafter/numbers.json`)"),
]


def main() -> int:
    text = CHANGES.read_text(encoding="utf-8")
    m = re.search(r"## Draft log row.*?```text\n(.*?)\n```", text, re.S)
    if not m:
        sys.exit("no drafted row")
    row = m.group(1)
    for key, value in FILL.items():
        if row.count(key) != 1:
            sys.exit(f"{key}: {row.count(key)} occurrences")
        row = row.replace(key, value)
    for old, new in EDITS:
        if row.count(old) != 1:
            sys.exit(f"edit not found once: {old[:60]!r}")
        row = row.replace(old, new)
    if re.search(r"<[a-z][^>]*>", row) or "\n" in row:
        sys.exit("a fill-in or a newline is left in the row")
    log = LOG.read_text(encoding="utf-8")
    if SHA in log:
        sys.exit("the log already holds v1.1's sha256")
    if not log.endswith("\n"):
        sys.exit("the log does not end with a newline")
    print(f"row: {len(row)} chars, {row.count('|') - 1} cells")
    if "--dry-run" not in sys.argv:
        LOG.write_text(log + row + "\n", encoding="utf-8")
        print("appended")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
