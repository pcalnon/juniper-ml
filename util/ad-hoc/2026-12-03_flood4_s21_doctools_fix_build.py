#!/usr/bin/env python3
"""
Build the fix-up commit for juniper-ml#2735 (ruling 51's checker) on the pull request's own head.

Project: juniper-ml
Sub-Project: ad-hoc tooling (Cursor flood-4 disposition, session 21)
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- built the lens corrections D1-D10 of tmp/flood4/session20/val/doctools/ onto #2735's head
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-30_flood4_s20_build_doctools_pr.py (the builder this runs, with the lens's string fixes);
         util/push_signed_commit.py (pushes what this writes onto the pull request's branch)

Why
---
Session 20's code lens returned 28 corrections for #2735 (``fixes.json`` and the copies it tested, under
``tmp/flood4/session20/val/doctools/proposed/``). While a dialog was open the Overtoad applied the platform's CodeQL
autofix to the test file (``0c07dd96``): it replaced ``from juniper_doc_tools.check_doc_links import validate_directory,
validate_file`` with ``import juniper_doc_tools.check_doc_links as cdl`` and qualified 5 of the 11 calls, so the other
6 raise ``NameError`` (8 of the file's 14 cases fail: one of the 6 is in a case run three ways) and the doc-tools suite
fails on every Python (the round-2 lens counted them; this docstring first said 6 of 13). The lens's own D1 used a different import, so its
proposed test file cannot be uploaded as it stands: it would undo the autofix the Overtoad chose.

What it does
------------
1. Exports the pull request's five files at ``--head`` and main's copies of the three documents the builder edits at
   ``--base-sha`` (``git show``, so every byte comes from a known commit), into ``--work``/head and ``--work``/base.
2. Checks that the head's checker is the one the lens patched (session 20's ``800c44ef``), so the lens's proposed
   checker (D7a, D7b, D8a) is that file plus those fixes and nothing else.
3. Takes the lens's proposed test file (D1-D4, D5a, D8b) and keeps the autofix's import: the two import lines the lens
   proposed become the autofix's one, and every bare ``validate_file(`` / ``validate_directory(`` call is qualified as
   ``cdl.``. Refuses if a bare call or the lens's import survives.
4. Runs the doctools builder (``--builder``, already carrying the lens's string fixes D5b, D5c, D9, D10a, D10b) with
   ``--base`` = the exported main copies and ``--code`` = the two code files, into ``--work``/final.
5. Prints ``diff -u`` of head against final for every file, for the record.

Usage
-----
    python3 util/ad-hoc/2026-12-03_flood4_s21_doctools_fix_build.py --head SHA --base-sha SHA --work DIR \\
        --proposed tmp/flood4/session20/val/doctools/proposed --builder util/ad-hoc/2026-11-30_flood4_s20_build_doctools_pr.py
"""

from __future__ import annotations

import argparse
import difflib
import re
import subprocess  # nosec B404 - runs git and the repository's own builder with fixed argument lists
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PR_FILES = (
    "CHANGELOG.md",
    "juniper-doc-tools/CHANGELOG.md",
    "juniper-doc-tools/README.md",
    "juniper-doc-tools/juniper_doc_tools/check_doc_links.py",
    "juniper-doc-tools/tests/test_cross_file_anchors.py",
)
BASE_FILES = ("CHANGELOG.md", "juniper-doc-tools/CHANGELOG.md", "juniper-doc-tools/README.md")
CHECKER = "juniper-doc-tools/juniper_doc_tools/check_doc_links.py"
TEST = "juniper-doc-tools/tests/test_cross_file_anchors.py"
S20_HEAD = "800c44ef93"  # session 20's signed commit: the checker the lens patched
LENS_IMPORTS = "from juniper_doc_tools import check_doc_links as cdl\nfrom juniper_doc_tools.check_doc_links import validate_directory, validate_file\n"
AUTOFIX_IMPORT = "import juniper_doc_tools.check_doc_links as cdl\n"
BARE_CALL = re.compile(r"(?<![\w.])(validate_file|validate_directory)\(")


def git_show(rev: str, path: str) -> str:
    proc = subprocess.run(["git", "-C", str(ROOT), "show", f"{rev}:{path}"], capture_output=True, text=True, check=False)  # nosec B603 B607
    if proc.returncode != 0:
        raise SystemExit(f"git show {rev}:{path}: {proc.stderr.strip()}")
    return proc.stdout


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def adapt_test(text: str) -> str:
    if text.count(LENS_IMPORTS) != 1:
        raise SystemExit("the lens's two import lines are not in its proposed test file exactly once")
    text = text.replace(LENS_IMPORTS, AUTOFIX_IMPORT, 1)
    text = BARE_CALL.sub(lambda m: "cdl." + m.group(1) + "(", text)
    if BARE_CALL.search(text) or "from juniper_doc_tools.check_doc_links import" in text or text.count(AUTOFIX_IMPORT) != 1:
        raise SystemExit("adapting the test file left a bare call or a second import form")
    return text


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--head", required=True, help="the pull request's head sha (full)")
    ap.add_argument("--base-sha", required=True, help="main's sha the head merged last (full)")
    ap.add_argument("--work", required=True, type=Path)
    ap.add_argument("--proposed", required=True, type=Path)
    ap.add_argument("--builder", required=True, type=Path)
    args = ap.parse_args()

    for rel in PR_FILES:
        write(args.work / "head" / rel, git_show(args.head, rel))
    for rel in BASE_FILES:
        write(args.work / "base" / rel, git_show(args.base_sha, rel))
    write(args.work / "base" / "BASE_SHA", args.base_sha + "\n")

    head_checker = (args.work / "head" / CHECKER).read_text(encoding="utf-8")
    if head_checker != git_show(S20_HEAD, CHECKER):
        raise SystemExit("the head's checker is not session 20's: the lens's proposed checker does not apply")
    lens_dir = args.proposed / "tmp/flood4/session20/fix/doctools/final"
    write(args.work / "code" / CHECKER, (lens_dir / CHECKER).read_text(encoding="utf-8"))
    write(args.work / "code" / TEST, adapt_test((lens_dir / TEST).read_text(encoding="utf-8")))

    proc = subprocess.run(  # nosec B603 - fixed argument list
        [sys.executable, str(args.builder), "--base", str(args.work / "base"), "--code", str(args.work / "code"), "--out", str(args.work / "final")],
        capture_output=True,
        text=True,
        check=False,
    )
    print(proc.stdout.strip())
    if proc.returncode != 0:
        print(proc.stderr.strip())
        return 1
    for rel in PR_FILES:
        a = (args.work / "head" / rel).read_text(encoding="utf-8").splitlines(keepends=True)
        b = (args.work / "final" / rel).read_text(encoding="utf-8").splitlines(keepends=True)
        sys.stdout.writelines(difflib.unified_diff(a, b, "head/" + rel, "final/" + rel, n=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
