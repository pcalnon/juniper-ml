#!/usr/bin/env python3
"""Widen a converted sibling's run_tests engine pins from ``<0.11.0`` to ``<0.12.0`` (pin policy B).

Project:     Juniper
Sub-Project: juniper-ml
Application: run_tests rollout (step 5 of the engine-extraction proposal, section 4.3)
Author:      Paul Calnon
Created:     2026-11-30
Status:      ad-hoc, single use (the four pin-B widening PRs)

Why
---
The Overtoad ruled pin policy B on 2026-11-30 (section 9.4 of
``notes/JUNIPER_2026-11-29_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-0-11-0-DESIGN.md``): every repo already
converted to the shared engine keeps its floor and widens its ceiling to ``<0.12.0`` before engine
0.11.0's Release, so one environment can hold a 0.11.x engine without a 0.10.x repo's runner suite
failing its "installed engine is in the spec's range" test. Section 9.2 of that design lists the
carriers: juniper-recurrence 5 lines in 5 files, juniper-data-client 5 in 4, juniper-cascor-client
5 in 4, juniper-cascor-worker 7 in 4.

Measured 2026-11-30, that table counts only the installs. The census finds juniper-recurrence 8 lines in 6
files (plus the two screen workflows' header comments and AGENTS.md's prose, all stating the screens' range) and
juniper-cascor-worker 12 in 7 (plus util/run_coverage.bash, docs/DEVELOPER_CHEATSHEET.md and a comment in
tests/test_run_tests.py, whose runner suite holds every stated range equal to the per-file gate's install).

What it does
------------
Walks one checkout (skipping ``tmp/``, VCS metadata, virtual environments, caches and
``CHANGELOG.md``), and finds every ``juniper-ci-tools`` requirement that carries a version
specifier. A requirement whose ceiling is exactly ``<OLD`` is a carrier; every other one is
reported and left alone (the docs and screen pins at ``<0.10.0`` stay, design section 9.2).

Default mode prints the census. ``--write`` rewrites the carriers' ceilings, and refuses unless the
carrier count equals ``--expect`` (lines) and ``--expect-files``. It also prints any other line in
the checkout that names the old ceiling text, so prose that would go stale is seen.

Usage
-----
    python3 util/ad-hoc/2026-11-30_widen_sibling_engine_pin_ceilings.py --root <checkout> --expect 5 --expect-files 4
    python3 util/ad-hoc/2026-11-30_widen_sibling_engine_pin_ceilings.py --root <checkout> --expect 5 --expect-files 4 --write

Exit 0 = census matched (and files written with --write); 1 = count mismatch; 2 = usage error.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SKIP_DIRS = {"tmp", ".git", ".venv", "venv", "node_modules", "__pycache__", ".mypy_cache", ".pytest_cache", ".ruff_cache", "htmlcov", "reports", "logs"}
SKIP_FILES = {"CHANGELOG.md"}
TEXT_SUFFIXES = {".py", ".toml", ".yml", ".yaml", ".md", ".txt", ".cfg", ".ini", ".bash", ".sh", ".json", ""}

# A juniper-ci-tools requirement with its specifier set (one or more comma-separated clauses).
REQUIREMENT = re.compile(r"juniper-ci-tools(?:\[[^\]]*\])?\s*(?P<spec>(?:[<>=!~]=?\s*[0-9][0-9A-Za-z.*+!-]*)(?:\s*,\s*[<>=!~]=?\s*[0-9][0-9A-Za-z.*+!-]*)*)")


def text_files(root: Path):
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts[:-1]) or not path.is_file():
            continue
        if path.is_symlink():
            # CLAUDE.md -> AGENTS.md: count and write the target once; an API upload of the link's path would
            # replace the symlink with a regular file.
            continue
        if path.name in SKIP_FILES or path.suffix not in TEXT_SUFFIXES:
            continue
        try:
            yield rel, path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue


def census(root: Path, old: str):
    carriers, others, prose = [], [], []
    for rel, text in text_files(root):
        for number, line in enumerate(text.splitlines(), 1):
            matches = list(REQUIREMENT.finditer(line))
            for match in matches:
                clauses = [clause.replace(" ", "") for clause in match.group("spec").split(",")]
                (carriers if f"<{old}" in clauses else others).append((rel, number, match.group(0)))
            if f"<{old}" in line.replace(" ", "") and not any(f"<{old}" in m.group("spec").replace(" ", "") for m in matches):
                prose.append((rel, number, line.strip()[:160]))
    return carriers, others, prose


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--root", type=Path, required=True, help="the sibling checkout")
    parser.add_argument("--old", default="0.11.0", help="the ceiling the engine pins carry now")
    parser.add_argument("--new", default="0.12.0", help="the ceiling they get")
    parser.add_argument("--expect", type=int, required=True, help="carrier lines expected (design section 9.2)")
    parser.add_argument("--expect-files", type=int, required=True, help="carrier files expected")
    parser.add_argument("--write", action="store_true", help="rewrite the carriers (default: report only)")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    if not (root / "pyproject.toml").is_file() and not (root / ".github").is_dir():
        print(f"{root}: not a repo checkout", file=sys.stderr)
        return 2

    carriers, others, prose = census(root, args.old)
    print(f"checkout {root}")
    print(f"carriers (ceiling <{args.old}): {len(carriers)} lines in {len({rel for rel, _, _ in carriers})} files")
    for rel, number, text in carriers:
        print(f"  WIDEN {rel}:{number}: {text}")
    print(f"other juniper-ci-tools ranges (left alone): {len(others)}")
    for rel, number, text in others:
        print(f"  keep  {rel}:{number}: {text}")
    if prose:
        print(f"other lines naming <{args.old} (check by hand): {len(prose)}")
        for rel, number, text in prose:
            print(f"  prose {rel}:{number}: {text}")

    files = {rel for rel, _, _ in carriers}
    if len(carriers) != args.expect or len(files) != args.expect_files:
        print(f"MISMATCH: expected {args.expect} lines in {args.expect_files} files", file=sys.stderr)
        return 1
    if not args.write:
        print("census matches; --write to rewrite")
        return 0

    for rel in sorted(files):
        path = root / rel
        text = path.read_text(encoding="utf-8")
        lines = text.splitlines(keepends=True)
        for _, number, _ in [c for c in carriers if c[0] == rel]:
            line = lines[number - 1]
            lines[number - 1] = REQUIREMENT.sub(lambda m: m.group(0).replace(f"<{args.old}", f"<{args.new}"), line)
        path.write_text("".join(lines), encoding="utf-8")
        print(f"wrote {rel}")
    after, _, _ = census(root, args.old)
    if after:
        print(f"FAILED: {len(after)} carriers remain", file=sys.stderr)
        return 1
    print(f"rewrote {len(carriers)} lines in {len(files)} files; no <{args.old} engine pin remains")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
