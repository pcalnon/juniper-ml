#!/usr/bin/env python3
"""Session 6: the log's v1.2 push row, from lane V12's patched draft (tmp/reeval-v1_2-review/patched_log_row.txt).

Fills {DATE}, {V1_2_SHA256}, {N_SCRIPTS}, {V1_2_RECORD} and {V1_2_REVIEW_DIR}; corrects the sentence on the scripts'
texts to what tmp/reeval/s6/edit_scripts.py changed; writes tmp/reeval/s6/log_row_final.txt; with --append, appends
the row to reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md (refusing if a v1.2 row exists).
Usage (from the checkout root): python3 -B tmp/reeval/s6/log_row.py [--append]
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path.cwd()
SRC = ROOT / "tmp" / "reeval-v1_2-review" / "patched_log_row.txt"
OUT = ROOT / "tmp" / "reeval" / "s6" / "log_row_final.txt"
LOG = ROOT / "reports" / "2026-12-03_lmu-skill-reevaluation" / "preregistration_phase1_log.md"
FILL = {
    "{DATE}": "2026-12-10",
    "{V1_2_SHA256}": "0058f7707d827d9c2897017e100d0f00a71f18707eb19877bc15fc1926800fb7",
    "{N_SCRIPTS}": "14",
    "{V1_2_RECORD}": "validation/prereg_v1_2_record.md",
    "{V1_2_REVIEW_DIR}": "validation/prereg-v1_2-review/",
}
OLD_SCRIPTS = "two of their refusal texts now say the script \"checks\" the pre-registration (v1.1's pre-push finding P-5);"
NEW_SCRIPTS = (
    "two of their refusal texts (v1.1's pre-push finding P-5) and six docstrings now say the script \"checks\" the "
    "pre-registration where they said it \"was written against\" it, and three refusal texts that named v1.1 name v1.2 "
    "(one through the version constant);"
)


def main() -> int:
    rows = [line for line in SRC.read_text(encoding="utf-8").splitlines() if line.startswith("| {DATE} (push) | v1.2 |")]
    if len(rows) != 1:
        sys.exit(f"{len(rows)} draft rows")
    row = rows[0]
    for key, value in FILL.items():
        row = row.replace(key, value)
    if row.count(OLD_SCRIPTS) != 1:
        sys.exit("the scripts sentence is not found once")
    row = row.replace(OLD_SCRIPTS, NEW_SCRIPTS)
    if re.search(r"\{[A-Z0-9_]+\}", row):
        sys.exit("an unfilled fill-in is left")
    OUT.write_text(row + "\n", encoding="utf-8")
    print(f"{len(row)} characters -> {OUT.relative_to(ROOT)}")
    if "--append" in sys.argv[1:]:
        log = LOG.read_text(encoding="utf-8")
        if "| v1.2 |" in log:
            sys.exit("the log already holds a v1.2 row")
        if not log.endswith("\n"):
            sys.exit("the log has no final newline")
        LOG.write_text(log + row + "\n", encoding="utf-8")
        print(f"appended to {LOG.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
