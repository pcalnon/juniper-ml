#!/usr/bin/env python3
"""Session 9: the log's v1.5 push row, from lane V15's patched draft (tmp/reeval-v1_5-review/patched_log_row.txt).

Adapted from tmp/reeval/s6/log_row.py. Fills {DATE}, {V1_5_SHA256}, {N_SCRIPTS}, {V1_5_RECORD}, {V1_5_REVIEW_DIR} and
{REEDIT_STATUS}; writes tmp/reeval/s9c/log_row_final.txt; with --append, appends the row to
reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md (refusing if a v1.5 row exists). Usage (from the
checkout root):
    python3 -B tmp/reeval/s9c/log_row.py DATE V1_5_SHA256 ["REEDIT_STATUS"] [--src FILE] [--append]
REEDIT_STATUS is session 8's fill-in (whether line L1's catalog re-edit started before the push); no catalog re-edit
follows v1.5, so it is optional and must not be left unfilled if the row carries it. The third run (2026-12-13) moved
the output out of session 8's directory: the first copy, shifted from tmp/reeval/s8/log_row.py, would have overwritten
tmp/reeval/s8/log_row_final.txt (its path was built from parts the version shifter does not see).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path.cwd()
SRC = ROOT / "tmp" / "reeval-v1_5-review" / "patched_log_row.txt"
OUT = ROOT / "tmp" / "reeval" / "s9c" / "log_row_final.txt"
LOG = ROOT / "reports" / "2026-12-03_lmu-skill-reevaluation" / "preregistration_phase1_log.md"


def main() -> int:
    argv = sys.argv[1:]
    append = "--append" in argv
    src = SRC
    if "--src" in argv:
        src = ROOT / argv[argv.index("--src") + 1]
        del argv[argv.index("--src"):argv.index("--src") + 2]
    args = [a for a in argv if a != "--append"]
    if len(args) not in (2, 3) or len(args[1]) != 64:
        sys.exit(__doc__)
    date, v15 = args[0], args[1]
    reedit = args[2] if len(args) == 3 else ""
    fill = {
        "{DATE}": date,
        "{V1_5_SHA256}": v15,
        "{N_SCRIPTS}": "14",
        "{V1_5_RECORD}": "validation/prereg_v1_5_record.md",
        "{V1_5_REVIEW_DIR}": "validation/prereg-v1_5-review/",
        "{REEDIT_STATUS}": reedit,
    }
    rows = [line for line in src.read_text(encoding="utf-8").splitlines() if line.startswith("| {DATE} (push) | v1.5 |")]
    if len(rows) != 1:
        sys.exit(f"{len(rows)} draft rows in {src}")
    row = rows[0]
    for key, value in fill.items():
        row = row.replace(key, value)
    if re.search(r"\{[A-Z0-9_]+\}", row) or (not reedit and "{REEDIT_STATUS}" in rows[0]):
        sys.exit("an unfilled fill-in is left")
    OUT.write_text(row + "\n", encoding="utf-8")
    print(f"{len(row)} characters -> {OUT.relative_to(ROOT)}")
    if append:
        log = LOG.read_text(encoding="utf-8")
        if "| v1.5 |" in log:
            sys.exit("the log already holds a v1.5 row")
        if not log.endswith("\n"):
            sys.exit("the log has no final newline")
        LOG.write_text(log + row + "\n", encoding="utf-8")
        print(f"appended to {LOG.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
