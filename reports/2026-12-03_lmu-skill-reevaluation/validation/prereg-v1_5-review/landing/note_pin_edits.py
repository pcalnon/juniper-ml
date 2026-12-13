#!/usr/bin/env python3
"""Session 9: record in the L2 and L3 notes the sha256 their scripts take when the constants move to v1.5.

Adapted from tmp/reeval/s8/note_pin_edits.py (v1.3 to v1.4); the third run (2026-12-13) made the landing date an
argument, because v1.5 lands on a later day than v1.4 did (2026-12-12; the first run's copy,
tmp/reeval/s9c/note_pin_edits_run1.py, wrote 2026-12-12 for both). Run AFTER tmp/reeval/s9/edit_scripts.py has moved the
constants (it reads the scripts' sha256 from disk and refuses if any still holds v1.4's). Each (old, new) pair must
occur exactly once, or nothing is written. Usage (from the checkout root):
    python3 -B tmp/reeval/s9c/note_pin_edits.py DATE [--part9-amended] [--dry-run]
where DATE is the landing date (YYYY-MM-DD, UTC), later than v1.4's 2026-12-12.
--part9-amended: v1.5 amends the pre-registration's Part 9, so D4.8's pointer names v1.5 too (not expected).
"""

from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path.cwd()
AD = ROOT / "util" / "ad-hoc"
L2 = ROOT / "notes" / "JUNIPER_2026-12-04_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md"
L3 = ROOT / "notes" / "JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-TOPOLOGY-VISUALIZATION-SURVEY.md"
V14 = "03cfac6505d317ad080b85c3726694509e43f56f7d5bafd4e8f21ff0239414ed"
FROZEN = "reports/2026-12-03_lmu-skill-reevaluation/validation/frozen"
# the four L2 scripts: (name, sha256 at v1.4, as the note's table gives it now)
L2_SCRIPTS = [
    ("2026-12-04_lmu_reeval_l2_common.py", "d6d0f3c759cd916c7470615aace3ec82b71b995d4ab93c500967a6db7f179ea5"),
    ("2026-12-04_lmu_reeval_l2_claims.py", "3a82c991eebebd4bae067799a360449d8e3170ca1dca2bbe57106fe2ea8b2cf0"),
    ("2026-12-04_lmu_reeval_l2_ocr.py", "7e9f6604d531950c6dc67be519465e1560108abf4b9fd20fd2516c619232d296"),
    ("2026-12-04_lmu_reeval_l2_repro_check.py", "3126d351cfb3207da88f28f0d203cfb1ea92a261f5317e8aa08c25d11fe20b0d"),
]
L3_SCRIPT = "2026-12-03_lmu_reeval_l3_topology_viz.py"
L3_V14 = "3313d42829297a837b6172acf7efeac4010fe38592e87e1e03c785bb57aaa55c"


def sha_of(name: str) -> str:
    data = (AD / name).read_bytes()
    if V14.encode() in data:
        sys.exit(f"{name} still holds v1.4's sha256: run edit_scripts.py first")
    return hashlib.sha256(data).hexdigest()


def l2_edits(part9: bool) -> list[tuple[str, str]]:
    new = {name: sha_of(name) for name, _ in L2_SCRIPTS}
    pairs = [(f"`{old}`", f"`{new[name]}`") for name, old in L2_SCRIPTS]
    pairs += [
        ("**Status**: v0.6, part A after its result review:", "**Status**: v0.7, part A after its result review:"),
        ("and v0.6 that they moved to its v1.4, which carries the Overtoad's rulings of 2026-12-11 (Part D4.10; the "
         "Validation record's v0.6 entry).",
         "v0.6 that they moved to its v1.4, which carries the Overtoad's rulings of 2026-12-11 (Part D4.10; the "
         "Validation record's v0.6 entry), and v0.7 that they moved to its v1.5, which carries the Overtoad's rulings of "
         "2026-12-12 (Part D4.10; the Validation record's v0.7 entry)."),
        (f"and v1.4 replaces v1.3 there in the pull request that lands this note's v0.6 (v1.3 is frozen as "
         f"`{FROZEN}/prereg_v1_3.md`);",
         f"v1.4 replaces v1.3 there in the pull request that lands this note's v0.6 (v1.3 is frozen as "
         f"`{FROZEN}/prereg_v1_3.md`), and v1.5 replaces v1.4 there in the pull request that lands this note's v0.7 "
         f"(v1.4 is frozen as `{FROZEN}/prereg_v1_4.md`);"),
        ("when its v1.2 landed (v0.4), when its v1.3 landed (v0.5) and when its v1.4 landed (v0.6), as PR-0.3 requires:",
         "when its v1.2 landed (v0.4), when its v1.3 landed (v0.5), when its v1.4 landed (v0.6) and when its v1.5 landed "
         "(v0.7), as PR-0.3 requires:"),
        ("before v1.3 and `44c845a9`, `acd10e5a`, `e3e974a6` and `99455dc0` before v1.4 (sha256, first 8 hex)",
         "before v1.3, `44c845a9`, `acd10e5a`, `e3e974a6` and `99455dc0` before v1.4 and `d6d0f3c7`, `3a82c991`, "
         "`7e9f6604` and `3126d351` before v1.5 (sha256, first 8 hex)"),
    ]
    if part9:
        pairs.append(("the pre-registration's Part 9, as v1.1 and v1.2 amend it)",
                      "the pre-registration's Part 9, as v1.1, v1.2 and v1.5 amend it)"))
    return pairs


def l2_entry(part9: bool, date: str) -> str:
    lines = [
        f"\n### v0.7 ({date})\n\n",
        "Made for the pull request that lands the pre-registration's v1.5; no number, source, route or ruling of D4 changed.\n\n",
        "- D4.10: the four scripts move to v1.5 (PR-0.3), in the lines that name the version (the sha256 constant and, where present, the version constant, the refusal message and the common module's header reference); their sha256 before the move are given, and the outputs keep the sha256 they recorded (v1.0's), as computed.\n",
        "- The header says where v1.5 replaces v1.4 and where v1.4 is frozen.\n",
    ]
    if part9:
        lines.append("- D4.8 points to the pre-registration's Part 9 as v1.1, v1.2 and v1.5 amend it.\n")
    return "".join(lines)


def l3_edits(date: str) -> list[tuple[str, str]]:
    n = sha_of(L3_SCRIPT)
    return [
        (f"(sha256 `{L3_V14[:8]}...{L3_V14[-6:]}` since its pre-registration constants and the two comments that name the "
         "version moved to v1.4 on 2026-12-12;",
         f"(sha256 `{n[:8]}...{n[-6:]}` since its pre-registration constants and the two comments that name the version "
         f"moved to v1.5 on {date}; `{L3_V14[:8]}...{L3_V14[-6:]}` from 2026-12-12, when they moved to v1.4;"),
        ("v1.2's until 2026-12-11, v1.3's until 2026-12-12, v1.4's since)",
         f"v1.2's until 2026-12-11, v1.3's until 2026-12-12, v1.4's until {date}, v1.5's since)"),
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
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry-run" in sys.argv[1:]
    part9 = "--part9-amended" in sys.argv[1:]
    if len(args) != 1 or not re.fullmatch(r"2026-12-(1[3-9]|2\d|3[01])", args[0]):
        sys.exit(__doc__)
    date = args[0]
    out = {L2: apply(L2, l2_edits(part9), l2_entry(part9, date)), L3: apply(L3, l3_edits(date))}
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
