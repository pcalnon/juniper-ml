#!/usr/bin/env python3
"""Session 9: move the 14 scripts' pre-registration constants from v1.4 to v1.5 (PR-0.3), by exact replacements.

Derived from tmp/reeval/s8/edit_scripts.py (v1.3 to v1.4): each of its "new" texts (with v1.4's sha256; no departure
added by v1.4) must occur exactly once in its file now; the v1.5 text is that text shifted by SHIFTS below (each shift
explicit and reviewed: the headers name only rules v1.5 does not change -- PR-0.7, PR-3.9, PR-4.4, PR-6.x, PR-8.x,
Part 4, Part 6 -- while v1.5 changes PR-2.2 and adds one sentence to Part 9, besides its header). Each (old, new) pair must occur exactly once, or
nothing is written; after the edits no file may hold v1.4's sha256, a ``PREREG_VERSION = "v1.4"`` line, a "v1.4's"
refusal text or a "(v1.4" header. Usage (from the checkout root):
    python3 -B tmp/reeval/s9/edit_scripts.py V1_5_SHA256 "DEPS" [--dry-run]
where DEPS names the PR-0.7 departures v1.5 adds ("" when none, the expected case). Prints each file's sha256.
"""

from __future__ import annotations

import hashlib
import importlib.util
import sys
from pathlib import Path

ROOT = Path.cwd()
V14 = "03cfac6505d317ad080b85c3726694509e43f56f7d5bafd4e8f21ff0239414ed"
_spec = importlib.util.spec_from_file_location("s8_edit_scripts", ROOT / "tmp" / "reeval" / "s8" / "edit_scripts.py")
S8 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S8)
ADDS_V14 = "v1.1 adds PR-0.7 (18) to (20), v1.2 adds PR-0.7 (21) and v1.3 adds PR-0.7 (22)"
SHIFTS = [
    ('PREREG_VERSION = "v1.4"', 'PREREG_VERSION = "v1.5"'),
    ("v1.1 to v1.4 change none of these rules", "v1.1 to v1.5 change none of these rules"),
    ("none of v1.1 to v1.4 changes these rules", "none of v1.1 to v1.5 changes these rules"),
    ("none of v1.2 to v1.4 changes these rules", "none of v1.2 to v1.5 changes these rules"),
    ("differs from v1.4's: refusing", "differs from v1.5's: refusing"),
    ("(v1.4: ", "(v1.5: "), ("(v1.4; ", "(v1.5; "), ("(v1.4, ", "(v1.5, "),
]


def shift(text: str, v15: str, deps: str) -> str:
    out = text.replace(f'PREREG_SHA256 = "{V14}"', f'PREREG_SHA256 = "{v15}"')
    for old, new in SHIFTS:
        out = out.replace(old, new)
    if deps:
        out = out.replace(ADDS_V14, f"v1.1 adds PR-0.7 (18) to (20), v1.2 adds PR-0.7 (21), v1.3 adds PR-0.7 (22) and v1.5 adds {deps}")
    return out


def edits(v15: str, deps: str) -> dict[str, list[tuple[str, str]]]:
    plan: dict[str, list[tuple[str, str]]] = {}
    for rel, pairs in S8.edits(V14, "").items():
        plan[rel] = []
        for _, now in pairs:
            new = shift(now, v15, deps)
            if new == now:
                sys.exit(f"{rel}: the shift changes nothing in {now[:90]!r}")
            plan[rel].append((now, new))
    return plan


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    v15, deps = sys.argv[1], sys.argv[2]
    dry = "--dry-run" in sys.argv[3:]
    if len(v15) != 64 or v15 == V14:
        sys.exit("give v1.5's sha256")
    plan = edits(v15, deps)
    out: dict[Path, str] = {}
    for rel, pairs in plan.items():
        path = ROOT / rel
        text = path.read_text(encoding="utf-8")
        for old, new in pairs:
            n = text.count(old)
            if n != 1:
                sys.exit(f"{rel}: {n} occurrences of {old[:90]!r}")
            text = text.replace(old, new)
        if V14 in text or 'PREREG_VERSION = "v1.4"' in text or "v1.4's" in text or "(v1.4" in text:
            sys.exit(f"{rel}: a v1.4 constant or message is left")
        out[path] = text
    for path, text in out.items():
        print(f"{path.relative_to(ROOT)} {sha(path.read_bytes())} -> {sha(text.encode('utf-8'))}")
        if not dry:
            path.write_text(text, encoding="utf-8")
    print(f"{len(out)} files {'checked (dry run)' if dry else 'written'}; {sum(len(p) for p in plan.values())} pairs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
