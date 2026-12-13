#!/usr/bin/env python3
"""Session 7: the log's v1.3 push row, from lane V13's patched draft (tmp/reeval-v1_3-review/patched_log_row.txt).

Adapted from tmp/reeval/s6/log_row.py. Fills {DATE}, {V1_3_SHA256}, {N_SCRIPTS}, {V1_3_RECORD}, {V1_3_REVIEW_DIR} and
{PART5_STATUS}; writes tmp/reeval/s7/log_row_final.txt; with --append, appends the row to
reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md (refusing if a v1.3 row exists). Usage (from the
checkout root):
    python3 -B tmp/reeval/s7/log_row.py DATE V1_3_SHA256 "PART5_STATUS" [--src FILE] [--append]
PART5_STATUS is the row's sentence on line L1's part 5 (whether it started before the push).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path.cwd()
SRC = ROOT / "tmp" / "reeval-v1_3-review" / "patched_log_row.txt"
OUT = ROOT / "tmp" / "reeval" / "s7" / "log_row_final.txt"
LOG = ROOT / "reports" / "2026-12-03_lmu-skill-reevaluation" / "preregistration_phase1_log.md"
# the scripts sentence, corrected to what tmp/reeval/s7/edit_scripts.py changed and to the build labels left to part 5
OLD_SCRIPTS = "the outputs they wrote before it keep the sha256 they recorded, as computed (PR-8.1)."
NEW_SCRIPTS = (
    "the 14 changed in 14 sha256 constants, 11 version constants, 12 header and comment lines that name the version "
    "(the two that list the departures adding PR-0.7 (22)) and two refusal texts that named v1.2 (the others name it "
    "through the version constant); the outputs they wrote before it keep the sha256 they recorded, as computed "
    "(PR-8.1), and the 12 labels with which line L1's build marks its outputs as computed under v1.2 "
    "(`util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py`) are left to line L1's part 5, which edits that script and "
    "rebuilds its outputs under v1.3."
)


def main() -> int:
    argv = sys.argv[1:]
    append = "--append" in argv
    src = SRC
    if "--src" in argv:
        src = ROOT / argv[argv.index("--src") + 1]
        del argv[argv.index("--src"):argv.index("--src") + 2]
    args = [a for a in argv if a != "--append"]
    if len(args) != 3 or len(args[1]) != 64:
        sys.exit(__doc__)
    date, v13, part5 = args
    fill = {
        "{DATE}": date,
        "{V1_3_SHA256}": v13,
        "{N_SCRIPTS}": "14",
        "{V1_3_RECORD}": "validation/prereg_v1_3_record.md",
        "{V1_3_REVIEW_DIR}": "validation/prereg-v1_3-review/",
        "{PART5_STATUS}": part5,
    }
    rows = [line for line in src.read_text(encoding="utf-8").splitlines() if line.startswith("| {DATE} (push) | v1.3 |")]
    if len(rows) != 1:
        sys.exit(f"{len(rows)} draft rows in {src}")
    row = rows[0]
    for key, value in fill.items():
        row = row.replace(key, value)
    if row.count(OLD_SCRIPTS) != 1:
        sys.exit("the scripts sentence is not found once")
    row = row.replace(OLD_SCRIPTS, NEW_SCRIPTS)
    if re.search(r"\{[A-Z0-9_]+\}", row):
        sys.exit("an unfilled fill-in is left")
    OUT.write_text(row + "\n", encoding="utf-8")
    print(f"{len(row)} characters -> {OUT.relative_to(ROOT)}")
    if append:
        log = LOG.read_text(encoding="utf-8")
        if "| v1.3 |" in log:
            sys.exit("the log already holds a v1.3 row")
        if not log.endswith("\n"):
            sys.exit("the log has no final newline")
        LOG.write_text(log + row + "\n", encoding="utf-8")
        print(f"appended to {LOG.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
