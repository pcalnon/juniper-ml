#!/usr/bin/env python3
"""Session 8: record pre-registration v1.4 in the evidence README (reports/2026-12-03_lmu-skill-reevaluation/README.md).

The README's entries of the version census (lane V14's patched copy of tmp/reeval/v1_4/version_mentions.txt): its
"PRESENT -- the new text for each" and "HISTORICAL, with the landing extending the text beside it" sections, parsed by
tmp/reeval/s8/version_mentions_apply.py's parser; then four table rows inserted after their v1.3 counterparts (v1.4's
record, v1.3 frozen, v1.4's DRAFT frozen, v1.4's review directory). Run after install_v14.py (it reads v1.4's sha256
from the sidecar and refuses while the sidecar holds v1.3's) and after the L4 record's re-record. Each old (and each
anchor) must occur exactly once, or nothing is written. Usage (from the checkout root):
    python3 -B tmp/reeval/s8/readme_edits.py CENSUS "REVIEW_SUMMARY" N_PREREG_FIXES DATE [--dry-run]
REVIEW_SUMMARY is the parenthesis for the record's row (for example "0 BLOCKER, 1 MAJOR, 4 MINOR, 6 NIT; 11 fixes").
"""

from __future__ import annotations

import hashlib
import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path.cwd()
R = ROOT / "reports" / "2026-12-03_lmu-skill-reevaluation"
README = R / "README.md"
DRAFT = R / "validation" / "frozen" / "prereg_v1_4_draft.md"
V13 = "05304d7e9b6e471806c21810c4016af0f034219266483d5d8620d4faf69c859b"
RECORD = "validation/prereg_v1_4_record.md"
REL = "reports/2026-12-03_lmu-skill-reevaluation/README.md"
_spec = importlib.util.spec_from_file_location("vma", ROOT / "tmp" / "reeval" / "s8" / "version_mentions_apply.py")
VMA = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(VMA)


def census_pairs(census: str) -> list[tuple[str, str]]:
    VMA.SECTIONS = ("PRESENT -- the new text for each", "HISTORICAL, with the landing extending")
    return [(old, new) for path, old, new in VMA.parse(census) if path == REL]


def rows(v14: str, draft: str, review: str, nfix: str) -> list[tuple[str, str]]:
    """(anchor row start, the row inserted after the anchor's whole line)."""
    return [
        ("| `validation/prereg_v1_3_record.md` |",
         f"| `{RECORD}` | v1.4's review record: the one-lane fidelity review of the DRAFT ({review}) and the pre-push check of the landing pull request |"),
        ("| `validation/frozen/prereg_v1_2.md` |",
         "| `validation/frozen/prereg_v1_3.md` | v1.3 as pushed on 2026-12-11 (sha256 prefix `05304d7e`), frozen when v1.4 replaced it |"),
        ("| `validation/frozen/prereg_v1_3_draft.md` |",
         f"| `validation/frozen/prereg_v1_4_draft.md` | The DRAFT of v1.4 that its fidelity review read (sha256 prefix `{draft[:8]}`); the review's {nfix} fixes to it give v1.4 |"),
        ("| `validation/prereg-v1_3-review/` |",
         "| `validation/prereg-v1_4-review/` | The v1.4 fidelity review's findings and fixes (`lane-V14/`); the drafter's change table, plan change list, log row and version census (`drafter/`); the landing's scripts and the scripts' checks (`landing/`); the pre-push check of the landing pull request (`prepush/`) |"),
    ]


def main() -> int:
    args = [a for a in sys.argv[1:] if a != "--dry-run"]
    dry = "--dry-run" in sys.argv[1:]
    if len(args) != 4:
        sys.exit(__doc__)
    census, review, nfix, date = Path(args[0]).read_text(encoding="utf-8"), args[1], args[2], args[3]
    side = (R / "preregistration_phase1.sha256").read_text(encoding="utf-8").split()[0]
    live = hashlib.sha256((R / "preregistration_phase1.md").read_bytes()).hexdigest()
    if side != live or side == V13:
        sys.exit(f"sidecar {side[:12]} / live {live[:12]}: install v1.4 first")
    draft = hashlib.sha256(DRAFT.read_bytes()).hexdigest()
    fill = {"{V1_4_PREFIX}": side[:8], "{V1_4_SHA256}": side, "{DATE}": date, "{V1_4_RECORD}": RECORD}
    text = README.read_text(encoding="utf-8")
    n = 0
    for old, new in census_pairs(census):
        old, new = old.replace("\\n", "\n"), new.replace("\\n", "\n")
        for key, value in fill.items():
            new = new.replace(key, value)
        if re.search(r"\{[A-Z0-9_]+\}", new):
            sys.exit(f"an unfilled fill-in is left in {new[:90]!r}")
        if text.count(old) != 1:
            sys.exit(f"{text.count(old)} occurrences of {old[:90]!r}")
        text, n = text.replace(old, new), n + 1
    lines = text.split("\n")
    for anchor, row in rows(side, draft, review, nfix):
        hits = [i for i, line in enumerate(lines) if line.startswith(anchor)]
        if len(hits) != 1:
            sys.exit(f"{len(hits)} rows start with {anchor!r}")
        lines.insert(hits[0] + 1, row)
    text = "\n".join(lines)
    before = hashlib.sha256(README.read_bytes()).hexdigest()
    print(f"{n} census edits, 4 rows; {README.relative_to(ROOT)} {before[:16]} -> {hashlib.sha256(text.encode()).hexdigest()[:16]}")
    if not dry:
        README.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
