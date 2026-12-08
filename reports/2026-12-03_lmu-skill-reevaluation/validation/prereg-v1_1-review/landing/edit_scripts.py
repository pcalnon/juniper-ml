#!/usr/bin/env python3
"""Session 4: move the 13 scripts' pre-registration constants from v1.0 to v1.1 (PR-0.3), by exact replacements.

Each (old, new) pair must occur exactly once in its file, or nothing is written. Usage (from the checkout root):
    python3 -B tmp/reeval-s4/edit_scripts.py V1_1_SHA256 [--dry-run]
Prints each file's sha256 before and after.
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path.cwd()
V0 = "8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba"
WRITTEN = "written against v1.0"
UNCHANGED = "v1.1 changes none of these rules"


def common(v1: str, version: bool = True) -> list[tuple[str, str]]:
    pairs = [(f'PREREG_SHA256 = "{V0}"', f'PREREG_SHA256 = "{v1}"')]
    if version:
        pairs.append(('PREREG_VERSION = "v1.0"', 'PREREG_VERSION = "v1.1"'))
    return pairs


def edits(v1: str) -> dict[str, list[tuple[str, str]]]:
    ad = "util/ad-hoc/"
    return {
        ad + "2026-12-03_lmu_reeval_l0_checks.py": common(v1) + [
            ("preregistration_phase1.md (v1.0: Part 6, PR-6.3 gates; PR-0.7; PR-8.1, PR-8.2);",
             f"preregistration_phase1.md (v1.1: Part 6, PR-6.3 gates; PR-0.7; PR-8.1, PR-8.2; {WRITTEN}, and {UNCHANGED} but adds PR-0.7 (18) to (20));"),
        ],
        ad + "2026-12-03_lmu_reeval_l0_n8_recompute.py": common(v1) + [
            ("preregistration_phase1.md (v1.0: PR-6.5, PR-3.9, PR-4.4, PR-0.7 (12));",
             f"preregistration_phase1.md (v1.1: PR-6.5, PR-3.9, PR-4.4, PR-0.7 (12); {WRITTEN}, and {UNCHANGED});"),
        ],
        ad + "2026-12-03_lmu_reeval_l0p_annotations.py": common(v1) + [
            ("preregistration_phase1.md (v1.0; PR-8.1, PR-8.2);",
             f"preregistration_phase1.md (v1.1; PR-8.1, PR-8.2; {WRITTEN}, and {UNCHANGED});"),
            ("#: The Phase-1 pre-registration this script was written against (v1.0; PR-0.3, PR-8.1).",
             f"#: The Phase-1 pre-registration this script checks (v1.1; {WRITTEN}; PR-0.3, PR-8.1)."),
        ],
        ad + "2026-12-03_lmu_reeval_l0p_ledger.py": common(v1) + [
            ("preregistration_phase1.md (v1.0: PR-6.1, PR-6.2, PR-6.4, PR-0.7, PR-8.1);",
             f"preregistration_phase1.md (v1.1: PR-6.1, PR-6.2, PR-6.4, PR-0.7, PR-8.1; {WRITTEN}, and {UNCHANGED} but adds PR-0.7 (18) to (20));"),
            ("#: The Phase-1 pre-registration this script was written against (v1.0; PR-0.3, PR-8.1).",
             f"#: The Phase-1 pre-registration this script checks (v1.1; {WRITTEN}; PR-0.3, PR-8.1)."),
        ],
        ad + "2026-12-03_lmu_reeval_l1_common.py": common(v1),
        ad + "2026-12-03_lmu_reeval_l3_topology_viz.py": common(v1) + [
            ("also checks the Phase-1 pre-registration's sha256 (v1.0), refuses to run on a mismatch, and records it.",
             "also checks the Phase-1 pre-registration's sha256 (v1.1; V4 was drawn against v1.0), refuses to run on a mismatch, and records it."),
            ("#: The Phase-1 pre-registration (v1.0). V4 checks and records it",
             "#: The Phase-1 pre-registration (v1.1; V4 was drawn against v1.0). V4 checks and records it"),
        ],
        ad + "2026-12-03_lmu_reeval_ld_common.py": common(v1) + [
            ("preregistration_phase1.md (v1.0, Part 4, PR-8.1);",
             f"preregistration_phase1.md (v1.1, Part 4, PR-8.1; {WRITTEN}, and {UNCHANGED});"),
        ],
        ad + "2026-12-04_lmu_reeval_l2_claims.py": common(v1, version=False) + [
            ("the pre-registration's sha256 differs from v1.0's: refusing", "the pre-registration's sha256 differs from v1.1's: refusing"),
        ],
        ad + "2026-12-04_lmu_reeval_l2_common.py": common(v1) + [
            ("preregistration_phase1.md (v1.0);", f"preregistration_phase1.md (v1.1; {WRITTEN});"),
        ],
        ad + "2026-12-04_lmu_reeval_l2_ocr.py": common(v1, version=False) + [
            ("the pre-registration's sha256 differs from v1.0's: refusing", "the pre-registration's sha256 differs from v1.1's: refusing"),
        ],
        ad + "2026-12-04_lmu_reeval_l2_repro_check.py": common(v1, version=False),
        ad + "2026-12-04_lmu_reeval_l3_v4_output_checks.py": common(v1) + [
            ("#: The Phase-1 pre-registration this script was written against (COMMON_RULES.md; the review's L3V4R-9).",
             f"#: The Phase-1 pre-registration this script records (v1.1; {WRITTEN}: COMMON_RULES.md; the review's L3V4R-9)."),
        ],
        ad + "2026-12-04_lmu_reeval_l4_envs.py": common(v1),
    }


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    v1 = sys.argv[1]
    dry = "--dry-run" in sys.argv[2:]
    if len(v1) != 64 or v1 == V0:
        sys.exit("give v1.1's sha256")
    plan = edits(v1)
    out: dict[Path, str] = {}
    for rel, pairs in plan.items():
        path = ROOT / rel
        text = path.read_text(encoding="utf-8")
        for old, new in pairs:
            n = text.count(old)
            if n != 1:
                sys.exit(f"{rel}: {n} occurrences of {old[:70]!r}")
            text = text.replace(old, new)
        if V0 in text or 'PREREG_VERSION = "v1.0"' in text:
            sys.exit(f"{rel}: a v1.0 constant is left")
        out[path] = text
    for path, text in out.items():
        before = sha(path.read_bytes())
        after = sha(text.encode("utf-8"))
        print(f"{path.relative_to(ROOT)} {before} -> {after}")
        if not dry:
            path.write_text(text, encoding="utf-8")
    print(f"{len(out)} files {'checked (dry run)' if dry else 'written'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
