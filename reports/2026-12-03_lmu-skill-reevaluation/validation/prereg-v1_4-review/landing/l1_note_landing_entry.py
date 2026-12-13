#!/usr/bin/env python3
"""Session 8: append the L1 note's "Landing edits, 2026-12-12 (session 8)" subsection (sessions 3, 5 and 7's precedent).

Run after tmp/reeval/s8/version_mentions_apply.py has edited the note (it refuses while the note still says
l1_common "holds v1.3's since the pull request that lands v1.3"). Usage (from the checkout root):
    python3 -B tmp/reeval/s8/l1_note_landing_entry.py [--dry-run]
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path.cwd()
NOTE = ROOT / "notes" / "JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md"
HEADING = "### Landing edits, 2026-12-12 (session 8)"
ENTRY = (
    "\n" + HEADING + "\n\n"
    "Made for the pull request that lands the pre-registration's v1.4; no grade, count, source or output changed.\n\n"
    "- The header records v1.4: that `util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py` holds v1.4's sha256 since the pull\n"
    "  request that lands v1.4, and v1.4's sha256, the rulings it carries (2026-12-11T22:32:51Z), where it replaces v1.3\n"
    "  and where v1.3 is frozen; the re-edit of line L1's catalog to those rulings is bound by v1.4. Found by the drafter\n"
    "  of v1.4 (`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_4-review/drafter/version_mentions.txt`).\n"
    "- The statements the rulings make stale (the status line's open readings, Part 5's, Part 6's, Part 7's and Part 9's\n"
    "  items 1 and 2) describe the catalog as part 5's result review edited it, which the outputs still carry: the\n"
    "  catalog's re-edit to the rulings brings them up to date in this note's next version.\n"
)


def main() -> int:
    dry = "--dry-run" in sys.argv[1:]
    text = NOTE.read_text(encoding="utf-8")
    if "and holds v1.3's since the pull request that lands v1.3)" in text:
        sys.exit("the note still says l1_common holds v1.3's: run version_mentions_apply.py first")
    if HEADING in text:
        sys.exit("the subsection exists already")
    if not text.endswith("\n"):
        sys.exit("no final newline")
    new = text + ENTRY
    print(f"{NOTE.relative_to(ROOT)} {hashlib.sha256(text.encode()).hexdigest()[:16]} -> {hashlib.sha256(new.encode()).hexdigest()[:16]}")
    if not dry:
        NOTE.write_text(new, encoding="utf-8")
    print("dry run" if dry else "written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
