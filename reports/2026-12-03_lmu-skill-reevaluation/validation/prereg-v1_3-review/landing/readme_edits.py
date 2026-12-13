#!/usr/bin/env python3
"""Session 7: record pre-registration v1.3 in the evidence README (reports/2026-12-03_lmu-skill-reevaluation/README.md).

Adapted from tmp/reeval/s6/readme_edits.py (v1.2). Run after install_v13.py (it reads v1.3's sha256 from the sidecar
and refuses while the sidecar holds v1.2's) and after the L4 record's re-record. Each (old, new) pair must occur exactly
once, or nothing is written. Usage (from the checkout root):
    python3 -B tmp/reeval/s7/readme_edits.py "REVIEW_SUMMARY" N_PREREG_FIXES DATE [--dry-run]
REVIEW_SUMMARY is the parenthesis for the record's row (for example "0 BLOCKER, 1 MAJOR, 4 MINOR, 6 NIT; 11 fixes");
N_PREREG_FIXES the number of the review's fixes to the DRAFT; DATE the UTC date of the L4 re-record (YYYY-MM-DD).
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path.cwd()
R = ROOT / "reports" / "2026-12-03_lmu-skill-reevaluation"
README = R / "README.md"
DRAFT = R / "validation" / "frozen" / "prereg_v1_3_draft.md"
V12 = "0058f7707d827d9c2897017e100d0f00a71f18707eb19877bc15fc1926800fb7"


def edits(v13: str, draft: str, review: str, nfix: str, date: str) -> list[tuple[str, str]]:
    return [
        ("the pre-registration is at v1.2.", "the pre-registration is at v1.3."),
        ("| `preregistration_phase1.md` | v1.2 (sha256 prefix `0058f770`), which carries the Overtoad's rulings of 2026-12-04, 2026-12-05 and 2026-12-08:",
         f"| `preregistration_phase1.md` | v1.3 (sha256 prefix `{v13[:8]}`), which carries the Overtoad's rulings of 2026-12-04, 2026-12-05, 2026-12-08 and 2026-12-10:"),
        ("| `preregistration_phase1.sha256` | Its sha256 (v1.2's), the constant every arc script checks:",
         "| `preregistration_phase1.sha256` | Its sha256 (v1.3's), the constant every arc script checks:"),
        ("| `validation/prereg_v1_2_record.md` |",
         f"| `validation/prereg_v1_3_record.md` | v1.3's review record: the one-lane fidelity review of the DRAFT ({review}) and the pre-push check of the landing pull request |\n"
         "| `validation/frozen/prereg_v1_2.md` | v1.2 as pushed on 2026-12-10 (sha256 prefix `0058f770`), frozen when v1.3 replaced it |\n"
         f"| `validation/frozen/prereg_v1_3_draft.md` | The DRAFT of v1.3 that its fidelity review read (sha256 prefix `{draft[:8]}`); the review's {nfix} fixes to it give v1.3 |\n"
         "| `validation/prereg_v1_2_record.md` |"),
        ("| `validation/prereg-v1_2-review/` |",
         "| `validation/prereg-v1_3-review/` | The v1.3 fidelity review's findings and fixes (`lane-V13/`); the drafter's change table, plan change list, log row and version census (`drafter/`); the landing's scripts and the scripts' checks (`landing/`); the pre-push check of the landing pull request (`prepush/`) |\n"
         "| `validation/prereg-v1_2-review/` |"),
        ("and a `SHA256SUMS`; v1.3 is to carry the rulings |", "and a `SHA256SUMS`; v1.3 carries the rulings |"),
        ("`validation/prereg_v1_1_record.md`), and under its v1.2 on 2026-12-10 in the same way (`validation/prereg_v1_2_record.md`).",
         "`validation/prereg_v1_1_record.md`), under its v1.2 on 2026-12-10 in the same way (`validation/prereg_v1_2_record.md`),\n"
         f"and under its v1.3 on {date} likewise (`validation/prereg_v1_3_record.md`)."),
        ("landed it, and hold v1.2's from the pull request that lands v1.2).",
         "landed it and v1.2's from the pull request that landed v1.2, and hold v1.3's from the pull request that lands v1.3)."),
    ]


def main() -> int:
    args = [a for a in sys.argv[1:] if a != "--dry-run"]
    if len(args) != 3:
        sys.exit(__doc__)
    review, nfix, date = args
    dry = "--dry-run" in sys.argv[1:]
    side = (R / "preregistration_phase1.sha256").read_text(encoding="utf-8").split()[0]
    live = hashlib.sha256((R / "preregistration_phase1.md").read_bytes()).hexdigest()
    if side == V12 or side != live:
        sys.exit(f"sidecar {side[:12]} / live {live[:12]}: install v1.3 first")
    draft = hashlib.sha256(DRAFT.read_bytes()).hexdigest()
    text = README.read_text(encoding="utf-8")
    for old, new in edits(side, draft, review, nfix, date):
        k = text.count(old)
        if k != 1:
            sys.exit(f"README: {k} occurrences of {old[:90]!r}")
        text = text.replace(old, new)
    print(f"README {hashlib.sha256(README.read_bytes()).hexdigest()[:16]} -> {hashlib.sha256(text.encode()).hexdigest()[:16]}")
    if not dry:
        README.write_text(text, encoding="utf-8")
    print("dry run" if dry else "written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
