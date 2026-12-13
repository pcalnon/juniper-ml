#!/usr/bin/env python3
"""Session 8: move the 14 scripts' pre-registration constants from v1.3 to v1.4 (PR-0.3), by exact replacements.

Derived from tmp/reeval/s7/edit_scripts.py (v1.2 to v1.3): each of its "new" texts (with v1.3's sha256 and its
departures "PR-0.7 (22)") must occur exactly once in its file now; the v1.4 text is that text shifted by SHIFTS below
(each shift is explicit and reviewed: the headers name only rules v1.4 does not change -- PR-0.7, PR-3.9, PR-4.4,
PR-6.x, PR-8.x, Part 4, Part 6 -- while v1.4 changes PR-2.2, PR-2.3, PR-5.1, PR-5.2 and PR-5.6). Each (old, new) pair
must occur exactly once, or nothing is written; after the edits no file may hold v1.3's sha256, a
``PREREG_VERSION = "v1.3"`` line, a "v1.3's" refusal text or a "(v1.3" header. Usage (from the checkout root):
    python3 -B tmp/reeval/s8/edit_scripts.py V1_4_SHA256 "DEPS" [--dry-run]
where DEPS names the PR-0.7 departures v1.4 adds ("" when none, the expected case). Prints each file's sha256.
"""

from __future__ import annotations

import hashlib
import importlib.util
import sys
from pathlib import Path

ROOT = Path.cwd()
V13 = "05304d7e9b6e471806c21810c4016af0f034219266483d5d8620d4faf69c859b"
S7_DEPS = "PR-0.7 (22)"
_spec = importlib.util.spec_from_file_location("s7_edit_scripts", ROOT / "tmp" / "reeval" / "s7" / "edit_scripts.py")
S7 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S7)
ADDS_V13 = "v1.1 adds PR-0.7 (18) to (20), v1.2 adds PR-0.7 (21) and v1.3 adds PR-0.7 (22)"
SHIFTS = [
    ('PREREG_VERSION = "v1.3"', 'PREREG_VERSION = "v1.4"'),
    ("v1.1 to v1.3 change none of these rules", "v1.1 to v1.4 change none of these rules"),
    ("none of v1.1 to v1.3 changes these rules", "none of v1.1 to v1.4 changes these rules"),
    ("neither v1.2 nor v1.3 changes these rules", "none of v1.2 to v1.4 changes these rules"),
    ("differs from v1.3's: refusing", "differs from v1.4's: refusing"),
    ("(v1.3: ", "(v1.4: "), ("(v1.3; ", "(v1.4; "), ("(v1.3, ", "(v1.4, "),
]


def shift(text: str, v14: str, deps: str) -> str:
    out = text.replace(f'PREREG_SHA256 = "{V13}"', f'PREREG_SHA256 = "{v14}"')
    for old, new in SHIFTS:
        out = out.replace(old, new)
    if deps:
        out = out.replace(ADDS_V13, f"v1.1 adds PR-0.7 (18) to (20), v1.2 adds PR-0.7 (21), v1.3 adds PR-0.7 (22) and v1.4 adds {deps}")
    return out


def edits(v14: str, deps: str) -> dict[str, list[tuple[str, str]]]:
    plan: dict[str, list[tuple[str, str]]] = {}
    for rel, pairs in S7.edits(V13, S7_DEPS).items():
        plan[rel] = []
        for _, now in pairs:
            new = shift(now, v14, deps)
            if new == now:
                sys.exit(f"{rel}: the shift changes nothing in {now[:90]!r}")
            plan[rel].append((now, new))
    return plan


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    v14, deps = sys.argv[1], sys.argv[2]
    dry = "--dry-run" in sys.argv[3:]
    if len(v14) != 64 or v14 == V13:
        sys.exit("give v1.4's sha256")
    plan = edits(v14, deps)
    out: dict[Path, str] = {}
    for rel, pairs in plan.items():
        path = ROOT / rel
        text = path.read_text(encoding="utf-8")
        for old, new in pairs:
            n = text.count(old)
            if n != 1:
                sys.exit(f"{rel}: {n} occurrences of {old[:90]!r}")
            text = text.replace(old, new)
        if V13 in text or 'PREREG_VERSION = "v1.3"' in text or "v1.3's" in text or "(v1.3" in text:
            sys.exit(f"{rel}: a v1.3 constant or message is left")
        out[path] = text
    for path, text in out.items():
        print(f"{path.relative_to(ROOT)} {sha(path.read_bytes())} -> {sha(text.encode('utf-8'))}")
        if not dry:
            path.write_text(text, encoding="utf-8")
    print(f"{len(out)} files {'checked (dry run)' if dry else 'written'}; {sum(len(p) for p in plan.values())} pairs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
