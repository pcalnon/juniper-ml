#!/usr/bin/env python3
"""Session 6: record in the L2 and L3 notes the sha256 their scripts take when the constants move to v1.2.

Run AFTER tmp/reeval/s6/edit_scripts.py has moved the constants (it reads the scripts' sha256 from disk and refuses
if any still holds v1.1's). Each (old, new) pair must occur exactly once, or nothing is written. Usage (from the
checkout root): python3 -B tmp/reeval/s6/note_pin_edits.py [--dry-run]
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path.cwd()
AD = ROOT / "util" / "ad-hoc"
L2 = ROOT / "notes" / "JUNIPER_2026-12-04_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md"
L3 = ROOT / "notes" / "JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-TOPOLOGY-VISUALIZATION-SURVEY.md"
V11 = "705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d"
FROZEN = "reports/2026-12-03_lmu-skill-reevaluation/validation/frozen"
# the four L2 scripts: (name, sha256 at v1.1, as the note's table gives it now)
L2_SCRIPTS = [
    ("2026-12-04_lmu_reeval_l2_common.py", "a8862406ef918bdbd8e0bc679115a1d293dd7c1cc743ac53fbb5c4a3ff474e0b"),
    ("2026-12-04_lmu_reeval_l2_claims.py", "09d2f68434df20156deadd75e53627e411b764a60b8d25057792f05acdb66e55"),
    ("2026-12-04_lmu_reeval_l2_ocr.py", "12b2cd2ce6a1183d27f592d5a264b050c59316714d95045b7ecf3530241c7373"),
    ("2026-12-04_lmu_reeval_l2_repro_check.py", "d8d5e7a867f5768a117ca1840283dc726dc6115249d81e29677cc6838bc219df"),
]
L3_SCRIPT = "2026-12-03_lmu_reeval_l3_topology_viz.py"


def sha_of(name: str) -> str:
    data = (AD / name).read_bytes()
    if V11.encode() in data:
        sys.exit(f"{name} still holds v1.1's sha256: run edit_scripts.py first")
    return hashlib.sha256(data).hexdigest()


def l2_edits() -> list[tuple[str, str]]:
    new = {name: sha_of(name) for name, _ in L2_SCRIPTS}
    pairs = [(f"`{old}`", f"`{new[name]}`") for name, old in L2_SCRIPTS]
    pairs += [
        ("**Status**: v0.3, part A after its result review:", "**Status**: v0.4, part A after its result review:"),
        ("(Part D4.10; the Validation record's \"For the Overtoad\" and its v0.3 entry).",
         "(Part D4.10; the Validation record's \"For the Overtoad\" and its v0.3 entry). v0.4 records that the same four "
         "scripts moved to the pre-registration's v1.2, which carries the Overtoad's rulings of 2026-12-08 (Part D4.10; "
         "the Validation record's v0.4 entry)."),
        (f"(v1.0 is frozen as `{FROZEN}/prereg_v1_0.md`);",
         f"(v1.0 is frozen as `{FROZEN}/prereg_v1_0.md`), and v1.2 replaces v1.1 there in the pull request that lands "
         f"this note's v0.4 (v1.1 is frozen as `{FROZEN}/prereg_v1_1.md`);"),
        ("Four changed again when the pre-registration's v1.1 landed (this note's v0.3), as PR-0.3 requires:",
         "Four changed again when the pre-registration's v1.1 landed (this note's v0.3), and again when its v1.2 landed "
         "(v0.4), as PR-0.3 requires:"),
        ("previously `6f75a1db`, `8d28b252`, `636baf7d` and `4495decd` (sha256, first 8 hex), now as the table gives them, "
         "in only the lines that name the pre-registration's version (the sha256 constant and, where present, the version "
         "constant, the refusal message and the common module's header reference).",
         "previously `6f75a1db`, `8d28b252`, `636baf7d` and `4495decd` before v1.1 and `a8862406`, `09d2f684`, `12b2cd2c` "
         "and `d8d5e7a8` before v1.2 (sha256, first 8 hex), now as the table gives them, in only the lines that name or "
         "check the pre-registration's version (the sha256 constant and, where present, the version constant, the "
         "refusal message, the common module's header reference and, at v1.2, the common module's check docstring)."),
    ]
    return pairs


L2_ENTRY = (
    "\n### v0.4 (2026-12-10)\n\n"
    "Made for the pull request that lands the pre-registration's v1.2; no number, source, route or ruling of D4 changed.\n\n"
    "- D4.10: the four scripts that moved to v1.1 move to v1.2 (PR-0.3), in the same lines and the common module's check "
    "docstring; their sha256 before the move are given, and the outputs keep the sha256 they recorded (v1.0's), as "
    "computed.\n"
    "- The header says where v1.2 replaces v1.1 and where v1.1 is frozen.\n"
)


def l3_edits() -> list[tuple[str, str]]:
    n = sha_of(L3_SCRIPT)
    return [
        ("(sha256 `08c9c04a...e27080` since its pre-registration constants, and the two comments that name the version, "
         "moved to v1.1 on 2026-12-07; `ea07ec3f...cd0a4f`",
         f"(sha256 `{n[:8]}...{n[-6:]}` since its pre-registration constants, the two comments that name the version and "
         "the pre-registration check's docstring and refusal text moved to v1.2 on 2026-12-10; `08c9c04a...e27080` "
         "from 2026-12-07, when they moved to v1.1; `ea07ec3f...cd0a4f`"),
        ("(v1.0's until 2026-12-07, v1.1's since)", "(v1.0's until 2026-12-07, v1.1's until 2026-12-10, v1.2's since)"),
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
    out = {L2: apply(L2, l2_edits(), L2_ENTRY), L3: apply(L3, l3_edits())}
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
