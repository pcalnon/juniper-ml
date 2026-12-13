#!/usr/bin/env python3
"""Session 7: move the 14 scripts' pre-registration constants from v1.2 to v1.3 (PR-0.3), by exact replacements.

Adapted from tmp/reeval/s6/edit_scripts.py (v1.1 to v1.2). Each (old, new) pair must occur exactly once in its file,
or nothing is written; after the edits no file may hold v1.2's sha256, a ``PREREG_VERSION = "v1.2"`` line or a
"v1.2's" refusal text. Usage (from the checkout root):
    python3 -B tmp/reeval/s7/edit_scripts.py V1_3_SHA256 "DEPS" [--dry-run]
where DEPS names the PR-0.7 departures v1.3 adds, as the header lines will say it (for example "PR-0.7 (22)"), or ""
when v1.3 adds none. Prints each file's sha256 before and after.
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path.cwd()
V12 = "0058f7707d827d9c2897017e100d0f00a71f18707eb19877bc15fc1926800fb7"
NONE_OF = "written against v1.0, and none of v1.1 to v1.3 changes these rules"


def common(v13: str, version: bool = True) -> list[tuple[str, str]]:
    pairs = [(f'PREREG_SHA256 = "{V12}"', f'PREREG_SHA256 = "{v13}"')]
    if version:
        pairs.append(('PREREG_VERSION = "v1.2"', 'PREREG_VERSION = "v1.3"'))
    return pairs


def adds(deps: str) -> str:
    """The departures clause of the two headers that list them."""
    if deps:
        return f"v1.1 adds PR-0.7 (18) to (20), v1.2 adds PR-0.7 (21) and v1.3 adds {deps}"
    return "v1.1 adds PR-0.7 (18) to (20) and v1.2 adds PR-0.7 (21)"


def edits(v13: str, deps: str) -> dict[str, list[tuple[str, str]]]:
    ad = "util/ad-hoc/"
    old_both = "written against v1.0; v1.1 and v1.2 change none of these rules, but v1.1 adds PR-0.7 (18) to (20) and v1.2 adds PR-0.7 (21)"
    new_both = f"written against v1.0; v1.1 to v1.3 change none of these rules, but {adds(deps)}"
    old_neither = "written against v1.0, and neither v1.1 nor v1.2 changes these rules"
    return {
        ad + "2026-12-03_lmu_reeval_l0_checks.py": common(v13) + [
            (f"(v1.2: Part 6, PR-6.3 gates; PR-0.7; PR-8.1, PR-8.2; {old_both});",
             f"(v1.3: Part 6, PR-6.3 gates; PR-0.7; PR-8.1, PR-8.2; {new_both});"),
        ],
        ad + "2026-12-03_lmu_reeval_l0_n8_recompute.py": common(v13) + [
            (f"(v1.2: PR-6.5, PR-3.9, PR-4.4, PR-0.7 (12); {old_neither});",
             f"(v1.3: PR-6.5, PR-3.9, PR-4.4, PR-0.7 (12); {NONE_OF});"),
        ],
        ad + "2026-12-03_lmu_reeval_l0p_annotations.py": common(v13) + [
            (f"(v1.2; PR-8.1, PR-8.2; {old_neither});", f"(v1.3; PR-8.1, PR-8.2; {NONE_OF});"),
            ("#: The Phase-1 pre-registration this script checks (v1.2; written against v1.0; PR-0.3, PR-8.1).",
             "#: The Phase-1 pre-registration this script checks (v1.3; written against v1.0; PR-0.3, PR-8.1)."),
        ],
        ad + "2026-12-03_lmu_reeval_l0p_ledger.py": common(v13) + [
            (f"(v1.2: PR-6.1, PR-6.2, PR-6.4, PR-0.7, PR-8.1; {old_both});",
             f"(v1.3: PR-6.1, PR-6.2, PR-6.4, PR-0.7, PR-8.1; {new_both});"),
            ("#: The Phase-1 pre-registration this script checks (v1.2; written against v1.0; PR-0.3, PR-8.1).",
             "#: The Phase-1 pre-registration this script checks (v1.3; written against v1.0; PR-0.3, PR-8.1)."),
        ],
        ad + "2026-12-03_lmu_reeval_l1_common.py": common(v13),
        ad + "2026-12-03_lmu_reeval_l3_topology_viz.py": common(v13) + [
            ("also checks the Phase-1 pre-registration's sha256 (v1.2; V4 was drawn against v1.0), refuses to run on a mismatch, and records it.",
             "also checks the Phase-1 pre-registration's sha256 (v1.3; V4 was drawn against v1.0), refuses to run on a mismatch, and records it."),
            ("#: The Phase-1 pre-registration (v1.2; V4 was drawn against v1.0). V4 checks and records it",
             "#: The Phase-1 pre-registration (v1.3; V4 was drawn against v1.0). V4 checks and records it"),
        ],
        ad + "2026-12-03_lmu_reeval_ld_common.py": common(v13) + [
            (f"(v1.2, Part 4, PR-8.1; {old_neither});", f"(v1.3, Part 4, PR-8.1; {NONE_OF});"),
        ],
        ad + "2026-12-04_lmu_reeval_l2_claims.py": common(v13, version=False) + [
            ("the pre-registration's sha256 differs from v1.2's: refusing", "the pre-registration's sha256 differs from v1.3's: refusing"),
        ],
        ad + "2026-12-04_lmu_reeval_l2_common.py": common(v13) + [
            ("preregistration_phase1.md (v1.2; written against v1.0);", "preregistration_phase1.md (v1.3; written against v1.0);"),
        ],
        ad + "2026-12-04_lmu_reeval_l2_ocr.py": common(v13, version=False) + [
            ("the pre-registration's sha256 differs from v1.2's: refusing", "the pre-registration's sha256 differs from v1.3's: refusing"),
        ],
        ad + "2026-12-04_lmu_reeval_l2_repro_check.py": common(v13, version=False),
        ad + "2026-12-04_lmu_reeval_l3_v4_output_checks.py": common(v13) + [
            ("#: The Phase-1 pre-registration this script records (v1.2; written against v1.0:",
             "#: The Phase-1 pre-registration this script records (v1.3; written against v1.0:"),
        ],
        ad + "2026-12-04_lmu_reeval_l4_envs.py": common(v13),
        ad + "2026-12-07_lmu_reeval_l4_compare_common.py": common(v13) + [
            ("preregistration_phase1.md (v1.2: PR-6.3, PR-6.4, PR-8.1, PR-8.2; written against v1.1, and v1.2 changes none of these rules);",
             "preregistration_phase1.md (v1.3: PR-6.3, PR-6.4, PR-8.1, PR-8.2; written against v1.1, and neither v1.2 nor v1.3 changes these rules);"),
        ],
    }


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    v13, deps = sys.argv[1], sys.argv[2]
    dry = "--dry-run" in sys.argv[3:]
    if len(v13) != 64 or v13 == V12:
        sys.exit("give v1.3's sha256")
    plan = edits(v13, deps)
    out: dict[Path, str] = {}
    for rel, pairs in plan.items():
        path = ROOT / rel
        text = path.read_text(encoding="utf-8")
        for old, new in pairs:
            n = text.count(old)
            if n != 1:
                sys.exit(f"{rel}: {n} occurrences of {old[:90]!r}")
            text = text.replace(old, new)
        if V12 in text or 'PREREG_VERSION = "v1.2"' in text or "v1.2's" in text or "(v1.2" in text:
            sys.exit(f"{rel}: a v1.2 constant or message is left")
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
