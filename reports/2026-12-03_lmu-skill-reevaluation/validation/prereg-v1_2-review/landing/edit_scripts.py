#!/usr/bin/env python3
"""Session 6: move the 14 scripts' pre-registration constants from v1.1 to v1.2 (PR-0.3), by exact replacements.

Also fixes v1.1's pre-push finding P-5 (refusal texts that say the constant's sha256 is the one the script "was written
against") and the same phrase in the docstrings that describe the constant. Each (old, new) pair must occur exactly once
in its file, or nothing is written. Usage (from the checkout root):
    python3 -B tmp/reeval/s6/edit_scripts.py V1_2_SHA256 "DEPS" [--dry-run]
where DEPS names the PR-0.7 departures v1.2 adds, as the header lines will say it (for example "PR-0.7 (21)").
Prints each file's sha256 before and after.
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path.cwd()
V11 = "705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d"
NEITHER = "written against v1.0, and neither v1.1 nor v1.2 changes these rules"
CHECKS = "this script checks"


def common(v12: str, version: bool = True) -> list[tuple[str, str]]:
    pairs = [(f'PREREG_SHA256 = "{V11}"', f'PREREG_SHA256 = "{v12}"')]
    if version:
        pairs.append(('PREREG_VERSION = "v1.1"', 'PREREG_VERSION = "v1.2"'))
    return pairs


def edits(v12: str, deps: str) -> dict[str, list[tuple[str, str]]]:
    ad = "util/ad-hoc/"
    both = f"written against v1.0; v1.1 and v1.2 change none of these rules, but v1.1 adds PR-0.7 (18) to (20) and v1.2 adds {deps}"
    return {
        ad + "2026-12-03_lmu_reeval_l0_checks.py": common(v12) + [
            ("(v1.1: Part 6, PR-6.3 gates; PR-0.7; PR-8.1, PR-8.2; written against v1.0, and v1.1 changes none of these rules but adds PR-0.7 (18) to (20));",
             f"(v1.2: Part 6, PR-6.3 gates; PR-0.7; PR-8.1, PR-8.2; {both});"),
        ],
        ad + "2026-12-03_lmu_reeval_l0_n8_recompute.py": common(v12) + [
            ("(v1.1: PR-6.5, PR-3.9, PR-4.4, PR-0.7 (12); written against v1.0, and v1.1 changes none of these rules);",
             f"(v1.2: PR-6.5, PR-3.9, PR-4.4, PR-0.7 (12); {NEITHER});"),
            ("not the {PREREG_SHA256} this script was written against: refusing", f"not the {{PREREG_SHA256}} {CHECKS}: refusing"),
        ],
        ad + "2026-12-03_lmu_reeval_l0p_annotations.py": common(v12) + [
            ("(v1.1; PR-8.1, PR-8.2; written against v1.0, and v1.1 changes none of these rules);",
             f"(v1.2; PR-8.1, PR-8.2; {NEITHER});"),
            ("#: The Phase-1 pre-registration this script checks (v1.1; written against v1.0; PR-0.3, PR-8.1).",
             "#: The Phase-1 pre-registration this script checks (v1.2; written against v1.0; PR-0.3, PR-8.1)."),
            ("the sha256 this script was written against", f"the sha256 {CHECKS}"),
        ],
        ad + "2026-12-03_lmu_reeval_l0p_ledger.py": common(v12) + [
            ("(v1.1: PR-6.1, PR-6.2, PR-6.4, PR-0.7, PR-8.1; written against v1.0, and v1.1 changes none of these rules but adds PR-0.7 (18) to (20));",
             f"(v1.2: PR-6.1, PR-6.2, PR-6.4, PR-0.7, PR-8.1; {both});"),
            ("#: The Phase-1 pre-registration this script checks (v1.1; written against v1.0; PR-0.3, PR-8.1).",
             "#: The Phase-1 pre-registration this script checks (v1.2; written against v1.0; PR-0.3, PR-8.1)."),
            ("the sha256 this script was written against", f"the sha256 {CHECKS}"),
        ],
        ad + "2026-12-03_lmu_reeval_l1_common.py": common(v12) + [
            ("Refuse to run unless the pre-registration's bytes are the version this line was written against.",
             f"Refuse to run unless the pre-registration's bytes are the version {CHECKS} (``PREREG_SHA256``)."),
        ],
        ad + "2026-12-03_lmu_reeval_l3_topology_viz.py": common(v12) + [
            ("also checks the Phase-1 pre-registration's sha256 (v1.1; V4 was drawn against v1.0), refuses to run on a mismatch, and records it.",
             "also checks the Phase-1 pre-registration's sha256 (v1.2; V4 was drawn against v1.0), refuses to run on a mismatch, and records it."),
            ("#: The Phase-1 pre-registration (v1.1; V4 was drawn against v1.0). V4 checks and records it",
             "#: The Phase-1 pre-registration (v1.2; V4 was drawn against v1.0). V4 checks and records it"),
            ('"""The Phase-1 pre-registration against the sha256 V4 was written against: refuses on a mismatch (COMMON_RULES)."""',
             f'"""The Phase-1 pre-registration against the sha256 {CHECKS} (``PREREG_SHA256``): refuses on a mismatch (COMMON_RULES)."""'),
            ("({PREREG_VERSION}) V4 was written against: refusing", f"({{PREREG_VERSION}}) {CHECKS}: refusing"),
        ],
        ad + "2026-12-03_lmu_reeval_ld_common.py": common(v12) + [
            ("(v1.1, Part 4, PR-8.1; written against v1.0, and v1.1 changes none of these rules);",
             f"(v1.2, Part 4, PR-8.1; {NEITHER});"),
        ],
        ad + "2026-12-04_lmu_reeval_l2_claims.py": common(v12, version=False) + [
            ("the pre-registration's sha256 differs from v1.1's: refusing", "the pre-registration's sha256 differs from v1.2's: refusing"),
        ],
        ad + "2026-12-04_lmu_reeval_l2_common.py": common(v12) + [
            ("preregistration_phase1.md (v1.1; written against v1.0);", "preregistration_phase1.md (v1.2; written against v1.0);"),
            ("Refuse to run unless the pre-registration's bytes are the version this line was written against.",
             f"Refuse to run unless the pre-registration's bytes are the version {CHECKS} (``PREREG_SHA256``)."),
        ],
        ad + "2026-12-04_lmu_reeval_l2_ocr.py": common(v12, version=False) + [
            ("the pre-registration's sha256 differs from v1.1's: refusing", "the pre-registration's sha256 differs from v1.2's: refusing"),
        ],
        ad + "2026-12-04_lmu_reeval_l2_repro_check.py": common(v12, version=False),
        ad + "2026-12-04_lmu_reeval_l3_v4_output_checks.py": common(v12) + [
            ("#: The Phase-1 pre-registration this script records (v1.1; written against v1.0:",
             "#: The Phase-1 pre-registration this script records (v1.2; written against v1.0:"),
        ],
        ad + "2026-12-04_lmu_reeval_l4_envs.py": common(v12),
        ad + "2026-12-07_lmu_reeval_l4_compare_common.py": common(v12) + [
            ("preregistration_phase1.md (v1.1: PR-6.3, PR-6.4, PR-8.1, PR-8.2);",
             "preregistration_phase1.md (v1.2: PR-6.3, PR-6.4, PR-8.1, PR-8.2; written against v1.1, and v1.2 changes none of these rules);"),
            ('"""Refuse to run unless the pre-registration is the version every script of this line was written against."""',
             f'"""Refuse to run unless the pre-registration is the version {CHECKS} (``PREREG_SHA256``)."""'),
            ("not v1.1's {PREREG_SHA256}: refusing to run", "not {PREREG_VERSION}'s {PREREG_SHA256}: refusing to run"),
        ],
    }


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    v12, deps = sys.argv[1], sys.argv[2]
    dry = "--dry-run" in sys.argv[3:]
    if len(v12) != 64 or v12 == V11:
        sys.exit("give v1.2's sha256")
    plan = edits(v12, deps)
    out: dict[Path, str] = {}
    for rel, pairs in plan.items():
        path = ROOT / rel
        text = path.read_text(encoding="utf-8")
        for old, new in pairs:
            n = text.count(old)
            if n != 1:
                sys.exit(f"{rel}: {n} occurrences of {old[:90]!r}")
            text = text.replace(old, new)
        if V11 in text or 'PREREG_VERSION = "v1.1"' in text or "v1.1's" in text:
            sys.exit(f"{rel}: a v1.1 constant or message is left")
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
