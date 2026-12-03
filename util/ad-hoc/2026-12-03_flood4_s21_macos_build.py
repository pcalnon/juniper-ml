#!/usr/bin/env python3
"""
Build ruling 52's macOS pull request over a given main, then measure its gate with each half of the change alone.

Project: juniper-ml
Sub-Project: ad-hoc tooling (Cursor flood-4 disposition, session 21)
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- session 21's build of "Add the suite to macOS" (ruling 52 in section 8 of
        notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md), with its lens's fixes M1-M8
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-30_flood4_s20_build_small_prs.py (the builder it runs);
         util/ad-hoc/2026-11-30_flood4_s20_macos_fetch_and_build.py and ..._s20_macos_gate_controls.py (session 20's
         versions, which hard-code session 20's directories)

Why
---
Session 20 built the PR over ``f549fa55`` and its lens returned SHIP-WITH-FIXES (M1-M8). The PR edits
``docs/REFERENCE.md`` (its version) and ``CHANGELOG.md`` like every juniper-ml pull request, so it is rebuilt over the main
it lands on. Session 20's two helpers read and write session 20's own directories; this takes them as arguments.

What it does
------------
1. Exports main's ``CHANGELOG.md``, ``docs/REFERENCE.md``, ``tests/test_ci_host_tooling_macos.py`` and ``ci.yml`` at
   ``--base-sha`` (``git show``) into ``--out``/base, and refuses if main's test file is not the one the edit in
   ``--code`` was made on (``--edit-base-sha``).
2. Runs the builder (``--pr macos``) with ``--code`` (the edited test file only) into ``--out``/final.
3. With ``--clone`` (a clean clone at ``--base-sha``): runs ``python3 -m unittest`` on the gate file with both halves of the
   change, ci.yml's half alone, the test's half alone, and neither, then restores the clone's two files.
Prints the version stamped and one line per gate run.

Usage
-----
    python3 util/ad-hoc/2026-12-03_flood4_s21_macos_build.py --base-sha SHA --edit-base-sha SHA --code DIR --out DIR \\
        --date YYYY-MM-DD [--clone DIR]
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess  # nosec B404 - runs git show, the builder and unittest with fixed argument lists
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUILDER = ROOT / "util" / "ad-hoc" / "2026-11-30_flood4_s20_build_small_prs.py"
CI = "." + "github/workflows/ci.yml"
TEST = "tests/test_ci_host_tooling_macos.py"
FILES = ("CHANGELOG.md", "docs/REFERENCE.md", TEST, CI)


def git_show(rev: str, path: str) -> str:
    proc = subprocess.run(["git", "-C", str(ROOT), "show", f"{rev}:{path}"], capture_output=True, text=True, check=False)  # nosec B603 B607
    if proc.returncode != 0:
        raise SystemExit(f"git show {rev}:{path}: {proc.stderr.strip()}")
    return proc.stdout


def gate(clone: Path, label: str) -> str:
    proc = subprocess.run([sys.executable, "-m", "unittest", TEST], cwd=clone, capture_output=True, text=True, check=False)  # nosec B603
    tail = [line for line in proc.stderr.splitlines() if re.match(r"^(Ran \d+ tests|OK|FAILED)", line)]
    failed = [line.split(" (")[0] for line in proc.stderr.splitlines() if line.startswith(("FAIL: ", "ERROR: "))]
    return f"[{label}] rc={proc.returncode}: {' '.join(tail)}" + (f" -- {', '.join(failed)}" if failed else "")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--base-sha", required=True)
    ap.add_argument("--edit-base-sha", required=True)
    ap.add_argument("--code", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--date", required=True)
    ap.add_argument("--clone", type=Path)
    args = ap.parse_args()
    base = args.out / "base"
    for rel in FILES:
        dest = base / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(git_show(args.base_sha, rel), encoding="utf-8")
    (base / "BASE_SHA").write_text(args.base_sha + "\n", encoding="utf-8")
    if (base / TEST).read_text(encoding="utf-8") != git_show(args.edit_base_sha, TEST):
        raise SystemExit(f"main's {TEST} moved since {args.edit_base_sha[:8]}, where the edit in --code was made: re-apply it")
    proc = subprocess.run(  # nosec B603 - fixed argument list
        [sys.executable, str(BUILDER), "--pr", "macos", "--base", str(base), "--code", str(args.code), "--out", str(args.out / "final"), "--date", args.date],
        capture_output=True,
        text=True,
        check=False,
    )
    print(proc.stdout.strip(), proc.stderr.strip())
    if proc.returncode != 0:
        return 1
    if args.clone is None:
        return 0
    clone = args.clone.resolve()
    final = args.out / "final"
    for rel in (CI, TEST):
        if (clone / rel).read_text(encoding="utf-8") != (base / rel).read_text(encoding="utf-8"):
            raise SystemExit(f"the clone's {rel} is not main's at {args.base_sha[:8]}: use a clean clone at that commit")
    try:
        for label, ci_from, test_from in (("both", final, final), ("ci.yml only", final, base), ("SUITES only", base, final), ("neither", base, base)):
            shutil.copyfile(ci_from / CI, clone / CI)
            shutil.copyfile(test_from / TEST, clone / TEST)
            print(gate(clone, label))
    finally:
        for rel in (CI, TEST):
            shutil.copyfile(base / rel, clone / rel)
    print("clone restored: " + ("yes" if all((clone / rel).read_bytes() == (base / rel).read_bytes() for rel in (CI, TEST)) else "NO"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
