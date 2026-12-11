#!/usr/bin/env python3
"""Session 7: append the L1 note's "Landing edits, 2026-12-11 (session 7)" subsection (session 5's precedent).

Run after tmp/reeval/s7/version_mentions_apply.py has edited the note (it refuses while the note still says L5's
pre-registration "waits" for PR-5.6's rule). Usage (from the checkout root):
    python3 -B tmp/reeval/s7/l1_note_landing_entry.py [--dry-run]
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path.cwd()
NOTE = ROOT / "notes" / "JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md"
HEADING = "### Landing edits, 2026-12-11 (session 7)"
ENTRY = (
    "\n" + HEADING + "\n\n"
    "Made for the pull request that lands the pre-registration's v1.3; no grade, count, source or output changed.\n\n"
    "- The header records v1.3: which version `util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py` holds, and v1.3's\n"
    "  sha256, the rulings it carries (2026-12-10T22:53:54Z), where it replaces v1.2 and where v1.2 is frozen; line L1's\n"
    "  part 5 is bound by v1.3.\n"
    "- Part 9, \"What remains\", items 1 and 3: L5's pre-registration no longer waits for PR-5.6's rule, which is NOT\n"
    "  MET; after one more budgeted part of line L1 it proceeds whatever the rule's state, with the coverage reported as\n"
    "  a limit (the Overtoad's ruling of 2026-12-10T22:53:54Z, which amends that of 2026-12-08T04:30:09Z). Found by the\n"
    "  drafter of v1.3 (`validation/prereg-v1_3-review/drafter/version_mentions.txt`).\n"
)


def main() -> int:
    dry = "--dry-run" in sys.argv[1:]
    text = NOTE.read_text(encoding="utf-8")
    if "L5's pre-registration also waits for PR-5.6's scoped rule" in text or "L5's pre-registration waits for it" in text:
        sys.exit("the note still says L5's pre-registration waits: run version_mentions_apply.py first")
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
