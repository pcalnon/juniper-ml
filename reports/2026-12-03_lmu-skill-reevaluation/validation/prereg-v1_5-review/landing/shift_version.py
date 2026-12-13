#!/usr/bin/env python3
"""Session 9: shift a landing helper of the previous session to the next pre-registration version.

Re-parameterized from tmp/reeval/s8/shift_version.py, which hardcoded v1.3 -> v1.4 (the S8 handoff's trap). With the
defaults it shifts a session-8 helper to session 9: v1.4 -> v1.5 first (through placeholders), then v1.3 -> v1.4, in
the forms v1.N, v1_N, V1N, v1N, v1-N, V1_N and V1.N (the hyphenated branch name and the upper-case fill-in key that
s8's shifter missed); the replaced version's full sha256 to the next one's; the plan v0.10 -> v0.11, then v0.9 ->
v0.10 (v0.N and v0_N), its full sha256 likewise; "Session 8"/"session 8" -> 9; and the scratch paths tmp/reeval/s8/ ->
tmp/reeval/s9/ (session 7's reusable tools under tmp/reeval/s7/ are untouched). It refuses a source that names the
NEWER version's sha256 (full or its 8-character prefix) or the newer plan's: such a helper was filled after its
install and must be shifted by hand. Review every shifted file's diff before using it.

Usage: python3 -B tmp/reeval/s9/shift_version.py SRC DEST
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

OLD_MINOR, NEW_MINOR = 4, 5  # the source's "new" version, and the next one
PREREG = {  # minor -> full sha256
    3: "05304d7e9b6e471806c21810c4016af0f034219266483d5d8620d4faf69c859b",
    4: "03cfac6505d317ad080b85c3726694509e43f56f7d5bafd4e8f21ff0239414ed",
}
PLAN_OLD, PLAN_NEW = 10, 11
PLAN = {
    9: "c96f244e8146a53c977b43f8f263aa5163613671ab7a86c934c074a40a19ac27",
    10: "97bf112b7639b8166078c7966b10b560e13022e51f47db94cf291f1940dcfc11",
}
SESSION_OLD, SESSION_NEW = 8, 9


def forms(minor: int) -> list[str]:
    return [f"v1.{minor}", f"v1_{minor}", f"V1{minor}", f"v1{minor}", f"v1-{minor}", f"V1_{minor}", f"V1.{minor}"]


def shift(text: str, src: Path) -> str:
    newest_sha = PREREG[OLD_MINOR]
    if newest_sha in text or newest_sha[:8] in text:
        sys.exit(f"{src}: it names v1.{OLD_MINOR}'s sha256 (filled after its install): shift it by hand")
    if PLAN[PLAN_OLD] in text or PLAN[PLAN_OLD][:8] in text:
        sys.exit(f"{src}: it names plan v0.{PLAN_OLD}'s sha256: shift it by hand")
    pairs: list[tuple[str, str]] = []
    # v1.OLD -> placeholder; v1.(OLD-1) -> v1.OLD; placeholder -> v1.NEW (longer forms first within each step)
    old_forms, prev_forms, new_forms = forms(OLD_MINOR), forms(OLD_MINOR - 1), forms(NEW_MINOR)
    order = sorted(range(len(old_forms)), key=lambda i: -len(old_forms[i]))
    for i in order:
        pairs.append((old_forms[i], f"\0P{i}\0"))
    pairs.append((PREREG[OLD_MINOR - 1], PREREG[OLD_MINOR]))
    pairs.append((PREREG[OLD_MINOR - 1][:8], PREREG[OLD_MINOR][:8]))
    for i in order:
        pairs.append((prev_forms[i], old_forms[i]))
    for i in order:
        pairs.append((f"\0P{i}\0", new_forms[i]))
    # the plan: v0.OLD -> placeholder; v0.(OLD-1) -> v0.OLD; placeholder -> v0.NEW
    pairs += [(f"v0.{PLAN_OLD}", "\0Q1\0"), (f"v0_{PLAN_OLD}", "\0Q2\0"),
              (PLAN[PLAN_OLD - 1], PLAN[PLAN_OLD]), (PLAN[PLAN_OLD - 1][:8], PLAN[PLAN_OLD][:8]),
              (f"v0.{PLAN_OLD - 1}", f"v0.{PLAN_OLD}"), (f"v0_{PLAN_OLD - 1}", f"v0_{PLAN_OLD}"),
              ("\0Q1\0", f"v0.{PLAN_NEW}"), ("\0Q2\0", f"v0_{PLAN_NEW}")]
    pairs += [(f"Session {SESSION_OLD}", f"Session {SESSION_NEW}"), (f"session {SESSION_OLD}", f"session {SESSION_NEW}")]
    for a, b in pairs:
        text = text.replace(a, b)
    if "\0" in text:
        sys.exit(f"{src}: a placeholder survived")
    return re.sub(rf"tmp/reeval/s{SESSION_OLD}/", f"tmp/reeval/s{SESSION_NEW}/", text)


def main() -> int:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, dest = Path(sys.argv[1]), Path(sys.argv[2])
    if dest.exists():
        sys.exit(f"{dest} exists: refusing to overwrite")
    dest.write_text(shift(src.read_text(encoding="utf-8"), src), encoding="utf-8")
    print(f"{src} -> {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
