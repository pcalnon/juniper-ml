#!/usr/bin/env python3
"""Session 7: record in the L2 and L3 notes the sha256 their scripts take when the constants move to v1.3.

Adapted from tmp/reeval/s6/note_pin_edits.py (v1.1 to v1.2). Run AFTER tmp/reeval/s7/edit_scripts.py has moved the
constants (it reads the scripts' sha256 from disk and refuses if any still holds v1.2's). Each (old, new) pair must
occur exactly once, or nothing is written. Usage (from the checkout root):
    python3 -B tmp/reeval/s7/note_pin_edits.py [--part9-amended] [--dry-run]
--part9-amended: v1.3 amends the pre-registration's Part 9, so D4.8's pointer names v1.3 too.
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path.cwd()
AD = ROOT / "util" / "ad-hoc"
L2 = ROOT / "notes" / "JUNIPER_2026-12-04_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md"
L3 = ROOT / "notes" / "JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-TOPOLOGY-VISUALIZATION-SURVEY.md"
V12 = "0058f7707d827d9c2897017e100d0f00a71f18707eb19877bc15fc1926800fb7"
FROZEN = "reports/2026-12-03_lmu-skill-reevaluation/validation/frozen"
# the four L2 scripts: (name, sha256 at v1.2, as the note's table gives it now)
L2_SCRIPTS = [
    ("2026-12-04_lmu_reeval_l2_common.py", "8eb27283ce8fcb22f12a313c8ba0fe0cc6370b40e24976a7c5187b4763a745db"),
    ("2026-12-04_lmu_reeval_l2_claims.py", "570f2fea3f0988368a6d4f3328a811c6dcafecc11849401656541eaf42330342"),
    ("2026-12-04_lmu_reeval_l2_ocr.py", "4d19e54829ba4a30e7ec25d0c0263845d71388dbea38a6d19daae630f97b0c64"),
    ("2026-12-04_lmu_reeval_l2_repro_check.py", "6485e4c8ed405082e2206e0fe82438f0ed22dd686a33aef5845d57f958a4a600"),
]
L3_SCRIPT = "2026-12-03_lmu_reeval_l3_topology_viz.py"


def sha_of(name: str) -> str:
    data = (AD / name).read_bytes()
    if V12.encode() in data:
        sys.exit(f"{name} still holds v1.2's sha256: run edit_scripts.py first")
    return hashlib.sha256(data).hexdigest()


def l2_edits(part9: bool) -> list[tuple[str, str]]:
    new = {name: sha_of(name) for name, _ in L2_SCRIPTS}
    pairs = [(f"`{old}`", f"`{new[name]}`") for name, old in L2_SCRIPTS]
    pairs += [
        ("**Status**: v0.4, part A after its result review:", "**Status**: v0.5, part A after its result review:"),
        ("v0.4 records that the same four scripts moved to the pre-registration's v1.2, which carries the Overtoad's "
         "rulings of 2026-12-08 (Part D4.10; the Validation record's v0.4 entry).",
         "v0.4 records that the same four scripts moved to the pre-registration's v1.2, which carries the Overtoad's "
         "rulings of 2026-12-08 (Part D4.10; the Validation record's v0.4 entry), and v0.5 that they moved to its v1.3, "
         "which carries the Overtoad's rulings of 2026-12-10 (Part D4.10; the Validation record's v0.5 entry)."),
        (f"and v1.2 replaces v1.1 there in the pull request that lands this note's v0.4 (v1.1 is frozen as "
         f"`{FROZEN}/prereg_v1_1.md`);",
         f"v1.2 replaces v1.1 there in the pull request that lands this note's v0.4 (v1.1 is frozen as "
         f"`{FROZEN}/prereg_v1_1.md`), and v1.3 replaces v1.2 there in the pull request that lands this note's v0.5 "
         f"(v1.2 is frozen as `{FROZEN}/prereg_v1_2.md`);"),
        ("Four changed again when the pre-registration's v1.1 landed (this note's v0.3), and again when its v1.2 landed "
         "(v0.4), as PR-0.3 requires:",
         "Four changed again when the pre-registration's v1.1 landed (this note's v0.3), when its v1.2 landed (v0.4) and "
         "when its v1.3 landed (v0.5), as PR-0.3 requires:"),
        ("before v1.1 and `a8862406`, `09d2f684`, `12b2cd2c` and `d8d5e7a8` before v1.2 (sha256, first 8 hex)",
         "before v1.1, `a8862406`, `09d2f684`, `12b2cd2c` and `d8d5e7a8` before v1.2 and `8eb27283`, `570f2fea`, "
         "`4d19e548` and `6485e4c8` before v1.3 (sha256, first 8 hex)"),
    ]
    if part9:
        pairs.append(("the pre-registration's Part 9, as v1.1 and v1.2 amend it)",
                      "the pre-registration's Part 9, as v1.1 to v1.3 amend it)"))
    return pairs


def l2_entry(part9: bool) -> str:
    lines = [
        "\n### v0.5 (2026-12-11)\n\n",
        "Made for the pull request that lands the pre-registration's v1.3; no number, source, route or ruling of D4 changed.\n\n",
        "- D4.10: the four scripts move to v1.3 (PR-0.3), in the lines that name the version (the sha256 constant and, where present, the version constant, the refusal message and the common module's header reference); their sha256 before the move are given, and the outputs keep the sha256 they recorded (v1.0's), as computed.\n",
        "- The header says where v1.3 replaces v1.2 and where v1.2 is frozen.\n",
    ]
    if part9:
        lines.append("- D4.8 points to the pre-registration's Part 9 as v1.1 to v1.3 amend it.\n")
    return "".join(lines)


def l3_edits() -> list[tuple[str, str]]:
    n = sha_of(L3_SCRIPT)
    return [
        ("(sha256 `3f11fa9b...d69146` since its pre-registration constants, the two comments that name the version and "
         "the pre-registration check's docstring and refusal text moved to v1.2 on 2026-12-10; `08c9c04a...e27080` "
         "from 2026-12-07, when they moved to v1.1;",
         f"(sha256 `{n[:8]}...{n[-6:]}` since its pre-registration constants and the two comments that name the version "
         "moved to v1.3 on 2026-12-11; `3f11fa9b...d69146` from 2026-12-10, when they, the pre-registration check's "
         "docstring and its refusal text moved to v1.2; `08c9c04a...e27080` from 2026-12-07, when they moved to v1.1;"),
        ("(v1.0's until 2026-12-07, v1.1's until 2026-12-10, v1.2's since)",
         "(v1.0's until 2026-12-07, v1.1's until 2026-12-10, v1.2's until 2026-12-11, v1.3's since)"),
    ]


def apply(path: Path, pairs: list[tuple[str, str]], tail: str = "") -> str:
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        k = text.count(old)
        if k != 1:
            sys.exit(f"{path.name}: {k} occurrences of {old[:90]!r}")
        text = text.replace(old, new)
    if tail:
        if not text.endswith("\n"):
            sys.exit(f"{path.name}: no final newline")
        text += tail
    return text


def main() -> int:
    dry = "--dry-run" in sys.argv[1:]
    part9 = "--part9-amended" in sys.argv[1:]
    out = {L2: apply(L2, l2_edits(part9), l2_entry(part9)), L3: apply(L3, l3_edits())}
    for path, text in out.items():
        before = hashlib.sha256(path.read_bytes()).hexdigest()
        after = hashlib.sha256(text.encode("utf-8")).hexdigest()
        print(f"{path.relative_to(ROOT)} {before[:16]} -> {after[:16]}")
        if not dry:
            path.write_text(text, encoding="utf-8")
    print("dry run" if dry else "written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
