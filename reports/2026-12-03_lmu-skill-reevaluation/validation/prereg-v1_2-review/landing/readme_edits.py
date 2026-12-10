#!/usr/bin/env python3
"""Session 6: record pre-registration v1.2 in the evidence README (reports/2026-12-03_lmu-skill-reevaluation/README.md).

Run after install_v12.py (it reads v1.2's sha256 from the sidecar and refuses while the sidecar holds v1.1's). The
review's counts are arguments. Each (old, new) pair must occur exactly once, or nothing is written. Usage (from the
checkout root):
    python3 -B tmp/reeval/s6/readme_edits.py "REVIEW_SUMMARY" [--dry-run]
where REVIEW_SUMMARY is the parenthesis for the record's row, for example "0 BLOCKER, 1 MAJOR, 4 MINOR, 6 NIT; 11 fixes".
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path.cwd()
R = ROOT / "reports" / "2026-12-03_lmu-skill-reevaluation"
README = R / "README.md"
V11 = "705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d"


def edits(v12: str, review: str) -> list[tuple[str, str]]:
    return [
        ("with the independent reference K5; the pre-registration is at v1.1.",
         "with the independent reference K5; the pre-registration is at v1.2."),
        ("| `preregistration_phase1.md` | v1.1 (sha256 prefix `705b5d9e`), which carries the Overtoad's rulings of 2026-12-04 and 2026-12-05:",
         f"| `preregistration_phase1.md` | v1.2 (sha256 prefix `{v12[:8]}`), which carries the Overtoad's rulings of 2026-12-04, 2026-12-05 and 2026-12-08:"),
        ("| `preregistration_phase1.sha256` | Its sha256 (v1.1's), the constant every arc script checks: LD's, L0's, L1's, L2's, L3's V4 and L4's environments (its PR-0.3, PR-8.1) |",
         "| `preregistration_phase1.sha256` | Its sha256 (v1.2's), the constant every arc script checks: LD's, L0's, L1's, L2's, L3's V4, L4's environments and L4's comparisons (its PR-0.3, PR-8.1) |"),
        ("| `validation/frozen/prereg_v1_1_final.md` |",
         f"| `validation/prereg_v1_2_record.md` | v1.2's review record: the one-lane fidelity review of the DRAFT ({review}) and the pre-push check of the landing pull request |\n"
         "| `validation/frozen/prereg_v1_1.md` | v1.1 as pushed on 2026-12-07 (sha256 prefix `705b5d9e`), frozen when v1.2 replaced it |\n"
         "| `validation/frozen/prereg_v1_2_draft.md` | The DRAFT of v1.2 that its fidelity review read; the review's fixes to it give v1.2 |\n"
         "| `validation/frozen/prereg_v1_1_final.md` |"),
        ("four of them hold v1.1's sha256 from the pull request that\nlands it).",
         "four of them hold v1.1's sha256 from the pull request that\nlands it, and v1.2's from the pull request that lands v1.2)."),
        ("| `validation/prereg-v1_2-rulings/` |",
         "| `validation/prereg-v1_2-review/` | The v1.2 fidelity review's findings and fixes (`lane-V12/`); the drafter's change table, plan change list and log row (`drafter/`); the landing's scripts and the scripts' checks (`landing/`); the pre-push check of the landing pull request (`prepush/`) |\n"
         "| `validation/prereg-v1_2-rulings/` |"),
        ("under the pre-registration's v1.1 on 2026-12-07 (`--build record`, no rebuild: only the pre-registration, the script's\n"
         "and the plan's sha256, the times and the disk count changed; the freeze files are byte-identical; `--verify` passes;\n"
         "`validation/prereg_v1_1_record.md`).",
         "under the pre-registration's v1.1 on 2026-12-07 (`--build record`, no rebuild: only the pre-registration, the script's\n"
         "and the plan's sha256, the times and the disk count changed; the freeze files are byte-identical; `--verify` passes;\n"
         "`validation/prereg_v1_1_record.md`), and under its v1.2 on 2026-12-09 in the same way (`validation/prereg_v1_2_record.md`)."),
    ]


def main() -> int:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    review = sys.argv[1]
    dry = "--dry-run" in sys.argv[2:]
    side = (R / "preregistration_phase1.sha256").read_text(encoding="utf-8").split()[0]
    live = hashlib.sha256((R / "preregistration_phase1.md").read_bytes()).hexdigest()
    if side == V11 or side != live:
        sys.exit(f"sidecar {side[:12]} / live {live[:12]}: install v1.2 first")
    text = README.read_text(encoding="utf-8")
    for old, new in edits(side, review):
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
