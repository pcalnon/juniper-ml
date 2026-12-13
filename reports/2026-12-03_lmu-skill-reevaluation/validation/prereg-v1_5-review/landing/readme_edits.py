#!/usr/bin/env python3
"""Session 9: record pre-registration v1.5 in the evidence README (reports/2026-12-03_lmu-skill-reevaluation/README.md).

The README's entries of the version census (lane V15's patched copy of tmp/reeval/v1_5/version_mentions.txt): its
"PRESENT -- the new text for each" and "HISTORICAL, with the landing extending the text beside it" sections, and (third run, 2026-12-13: no catalog re-edit
follows v1.5, so this landing updates them) the section of statements made stale by the rulings, whose title begins
"Not version mentions, but made false", parsed by tmp/reeval/s9/version_mentions_apply.py's parser; then four table rows inserted after their v1.4 counterparts (v1.5's
record, v1.4 frozen, v1.5's DRAFT frozen, v1.5's review directory). Run after install_v15.py (it reads v1.5's sha256
from the sidecar and refuses while the sidecar holds v1.4's) and after the L4 record's re-record. Each old (and each
anchor) must occur exactly once, or nothing is written. Usage (from the checkout root):
    python3 -B tmp/reeval/s9c/readme_edits.py CENSUS "REVIEW_SUMMARY" N_PREREG_FIXES DATE [--dry-run]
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
DRAFT = R / "validation" / "frozen" / "prereg_v1_5_draft.md"
V14 = "03cfac6505d317ad080b85c3726694509e43f56f7d5bafd4e8f21ff0239414ed"
RECORD = "validation/prereg_v1_5_record.md"
REL = "reports/2026-12-03_lmu-skill-reevaluation/README.md"
_spec = importlib.util.spec_from_file_location("vma", ROOT / "tmp" / "reeval" / "s8" / "version_mentions_apply.py")
VMA = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(VMA)


def census_pairs(census: str) -> list[tuple[str, str]]:
    VMA.SECTIONS = ("PRESENT -- the new text for each", "HISTORICAL, with the landing extending",
                    "Not version mentions, but made false")
    return [(old, new) for path, old, new in VMA.parse(census) if path == REL]


def rows(v15: str, draft: str, review: str, nfix: str) -> list[tuple[str, str]]:
    """(anchor row start, the row inserted after the anchor's whole line)."""
    return [
        ("| `validation/prereg_v1_4_record.md` |",
         f"| `{RECORD}` | v1.5's review record: the one-lane fidelity review of the DRAFT ({review}) and the pre-push check of the landing pull request |"),
        ("| `validation/frozen/prereg_v1_3.md` |",
         "| `validation/frozen/prereg_v1_4.md` | v1.4 as pushed on 2026-12-12 (sha256 prefix `03cfac65`), frozen when v1.5 replaced it |"),
        ("| `validation/frozen/prereg_v1_4_draft.md` |",
         f"| `validation/frozen/prereg_v1_5_draft.md` | The DRAFT of v1.5 that its fidelity review read (sha256 prefix `{draft[:8]}`); "
         + ("the review's one fix to it gives v1.5 |" if nfix == "1" else f"the review's {nfix} fixes to it give v1.5 |")),
        ("| `validation/prereg-v1_4-review/` |",
         "| `validation/prereg-v1_5-review/` | The v1.5 fidelity review's findings and fixes (`lane-V15/`); the drafter's change table, plan change list, log row and version census (`drafter/`); the landing's scripts and the scripts' checks (`landing/`); the pre-push check of the landing pull request (`prepush/`) |"),
    ]


def main() -> int:
    args = [a for a in sys.argv[1:] if a != "--dry-run"]
    dry = "--dry-run" in sys.argv[1:]
    if len(args) != 4:
        sys.exit(__doc__)
    census, review, nfix, date = Path(args[0]).read_text(encoding="utf-8"), args[1], args[2], args[3]
    side = (R / "preregistration_phase1.sha256").read_text(encoding="utf-8").split()[0]
    live = hashlib.sha256((R / "preregistration_phase1.md").read_bytes()).hexdigest()
    if side != live or side == V14:
        sys.exit(f"sidecar {side[:12]} / live {live[:12]}: install v1.5 first")
    draft = hashlib.sha256(DRAFT.read_bytes()).hexdigest()
    fill = {"{V1_5_PREFIX}": side[:8], "{V1_5_SHA256}": side, "{DATE}": date, "{V1_5_RECORD}": RECORD}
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
